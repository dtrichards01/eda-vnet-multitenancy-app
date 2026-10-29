#!/usr/bin/env python3
import eda_config as ecfg
import eda_common as eda
from utils.schema import CONFIG_SCHEMA
import json
import utils.interface as intfutils
from services.intents.common.utils import NxosUtils
from common.constants import PLATFORM_NXOS, SCOPE_GLOBAL
from utils.log import log_msg
from services.intents.common.imports import (
    routedinterface as api_routedintf,
    vlanstate as api_vlanstate,
    Y_METADATA,
    Y_NAME,
)


class NxosBaseConfigHandler:
    def handle_cr(self, cr_obj: api_routedintf.RoutedInterface, configured_rtr_name, node_cr, if_info, ingress_ref_map, egress_ref_map):
        node_name = node_cr[Y_METADATA][Y_NAME]
        configs = []
        norm_intf_name = if_info.get('interface')
        node_intf_name = if_info.get('nodeInterface')
        intf_res = if_info.get('interfaceResource')
        isLoopback = if_info.get('isLoopback')

        n_intf_tuple = intfutils.get_node_interface_info(norm_intf_name=norm_intf_name, node_cr=node_cr, isLoopback=isLoopback)
        vlan_id = self._get_vlan_id(cr_obj=cr_obj, node_name=node_name, norm_intf_name=norm_intf_name, isLoopback=isLoopback)
        sub_intf_name = NxosUtils.get_subif_name(ifname=n_intf_tuple[0], subif_index=vlan_id)
        self._add_sub_if_config(cr_obj=cr_obj,
                                configured_rtr_name=configured_rtr_name,
                                vlan_id=vlan_id,
                                sub_intf_name=sub_intf_name,
                                intf_path=n_intf_tuple[1],
                                configs=configs)

        self._add_nw_inst_config(cr_obj=cr_obj,
                                 configured_rtr_name=configured_rtr_name,
                                 sub_intf_name=sub_intf_name,
                                 intf_name=n_intf_tuple[0],
                                 vlan_id=vlan_id,
                                 configs=configs)

        # create node config cr
        eda.update_cr(schema=CONFIG_SCHEMA,
                      name=f'rtrif-{cr_obj.metadata.name}-{node_name}',
                      spec={'node-endpoint': node_name, 'configs': configs})
        rtr_if_info = {
            api_vlanstate.constants.Y_INTERFACE: norm_intf_name,
            api_vlanstate.constants.Y_NODEINTERFACE: node_intf_name,
            api_vlanstate.constants.Y_NODESUBINTERFACE: sub_intf_name,
            api_vlanstate.constants.Y_NODE: node_name,
            api_vlanstate.constants.Y_OPERATINGSYSTEM: PLATFORM_NXOS,
            api_vlanstate.constants.Y_SUBINTERFACEINDEX: int(vlan_id),
            api_vlanstate.constants.Y_INTERFACERESOURCE: intf_res
        }
        if isLoopback is False:
            rtr_if_info[api_vlanstate.constants.Y_VLANID] = vlan_id

        return rtr_if_info

    def _add_nw_inst_config(self, cr_obj: api_routedintf.RoutedInterface, configured_rtr_name, sub_intf_name, intf_name, vlan_id, configs):
        if_ref_path = f"/System/intf-items/encrtd-items/EncRtdIf-list[id='{sub_intf_name}']"
        configs.append(NxosUtils.get_router_intf_attachment_config(ref_path=if_ref_path, router_name=configured_rtr_name))

    def _add_sub_if_config(self, cr_obj: api_routedintf.RoutedInterface, configured_rtr_name, vlan_id, sub_intf_name, intf_path, configs):
        """
        interface Ethernet1/4.103
            description vnet3-rif-nxos-desc
            encapsulation dot1q 103
            vrf member rtr1
            no ip redirects
            ip address 37.4.4.1/24
            ip address 38.4.4.1/24 secondary
            ipv6 address cafe:37::1/124
            ipv6 address cafe:38::1/124
            no shutdown
        """

        desc = cr_obj.spec.description if cr_obj.spec.description is not None else cr_obj.metadata.name
        subif_cfg = {
            'adminSt': 'up',
            'descr': desc,
            'encap': f'vlan-{vlan_id}',
            "rtvrfMbr-items": {
                "tDn": f"/System/inst-items/Inst-list[name='{configured_rtr_name}']"
            }
        }
        configs.append({
            "path": f'.System.intf-items.encrtd-items.EncRtdIf-list{{.id=="{sub_intf_name}"}}',
            "config": json.dumps(subif_cfg),
            "operation": "Create"
        })
        self._add_subif_ip_config(cr_obj=cr_obj, sub_intf_name=sub_intf_name, vlan_id=vlan_id, configs=configs)

        # no switchport config on parent port
        """
        interface Ethernet1/4
            no switchport
            no shutdown
        """
        configs.append({
            "path": intf_path,
            "config": json.dumps({
                "adminSt": "up",
                "layer": "Layer3",
                "accessVlan": "unknown",
                "nativeVlan": "unknown",
                "userCfgdFlags": 'admin_state'
            }),
            "operation": "Update"
        })

    def _get_vlan_id(self, cr_obj: api_routedintf.RoutedInterface, node_name, norm_intf_name, isLoopback=False):
        if isLoopback is True:
            return "0"

        vlan_id = cr_obj.spec.vlan_id
        if vlan_id == 'pool':
            vlan_pool_obj = ecfg.Pool(name=cr_obj.spec.vlan_pool, scope=SCOPE_GLOBAL, type=ecfg.Pool.TYPE_INDEX)
            vlan_id = str(vlan_pool_obj.alloc(f'rif-{cr_obj.metadata.name}'))
            log_msg(f'Got VLAN allocation for {node_name}-{norm_intf_name}: {vlan_id}')

        vlan_strs = [v.strip() for v in vlan_id.split(',')] if ',' in vlan_id else [vlan_id]
        for vid in vlan_strs:
            if vid.isdigit():
                return vid
            elif vid == 'untagged':
                return "0"
            elif '-' in vid:
                v_range = vid.split('-')
                return v_range[0]
        return "0"

    def _add_subif_ip_config(self, cr_obj: api_routedintf.RoutedInterface, sub_intf_name, vlan_id, configs: list):
        ipv4_addrs_cfg, v4_networks = NxosUtils.build_address_config(ip_addresses=cr_obj.spec.ipv4_addresses, tag=vlan_id)
        if len(ipv4_addrs_cfg) > 0:
            v4_cfg = {
                'addr-items': {
                    'Addr-list': ipv4_addrs_cfg
                }
            }

            configs.append({
                'path': f'.System.ipv4-items.inst-items.dom-items.Dom-list{{.name=="{cr_obj.spec.router}"}}',
                'config': json.dumps({'name': cr_obj.spec.router}),
                'operation': 'Create'
            })
            configs.append({
                'path': f'.System.ipv4-items.inst-items.dom-items.Dom-list{{.name=="{cr_obj.spec.router}"}}.if-items.If-list{{.id=="{sub_intf_name}"}}',
                'config': json.dumps(v4_cfg),
                'operation': 'Create'
            })

            # add sub-network to address family to advertise
            configs.append({
                "path": f'.System.bgp-items.inst-items.dom-items.Dom-list{{.name=="{cr_obj.spec.router}"}}.af-items.DomAf-list{{.type=="ipv4-ucast"}}',
                "config": json.dumps({
                    'prefix-items': {
                        'AdvPrefix-list': v4_networks
                    }
                }),
                "operation": "Update"})

        ipv6_addrs_cfg, v6_networks = NxosUtils.build_address_config(ip_addresses=cr_obj.spec.ipv6_addresses, tag=vlan_id, isV4=False)

        if len(ipv6_addrs_cfg) > 0:
            v6_cfg = {
                'addr-items': {
                    'Addr-list': ipv6_addrs_cfg
                }
            }
            configs.append({
                'path': f'.System.ipv6-items.inst-items.dom-items.Dom-list{{.name=="{cr_obj.spec.router}"}}',
                'config': json.dumps({'name': cr_obj.spec.router}),
                'operation': 'Create'
            })
            configs.append({
                'path': f'.System.ipv6-items.inst-items.dom-items.Dom-list{{.name=="{cr_obj.spec.router}"}}.if-items.If-list{{.id=="{sub_intf_name}"}}',
                'config': json.dumps(v6_cfg),
                'operation': 'Create'
            })
            # add sub-network to address family to advertise
            configs.append({
                "path": f'.System.bgp-items.inst-items.dom-items.Dom-list{{.name=="{cr_obj.spec.router}"}}.af-items.DomAf-list{{.type=="ipv6-ucast"}}',
                "config": json.dumps({
                    'prefix-items': {
                        'AdvPrefix-list': v6_networks
                    }
                }),
                "operation": "Update"})
