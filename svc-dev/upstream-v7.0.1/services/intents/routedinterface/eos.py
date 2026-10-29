#!/usr/bin/env python3
import eda_config as ecfg
import eda_common as eda
import json
import utils.interface as intfutils
from utils.schema import CONFIG_SCHEMA
from services.intents.common.utils import EosUtils
from common.constants import PLATFORM_EOS, SCOPE_GLOBAL, TAG_PLATFORM
from utils.log import log_msg
from services.intents.common.imports import (
    routedinterface as api_routedintf,
    vlanstate as api_vlanstate,
    Y_METADATA,
    Y_NAME,
    Y_SPEC,
)


class EosBaseConfigHandler:
    def handle_cr(self, cr_obj: api_routedintf.RoutedInterface, configured_rtr_name, node_cr, if_info, ingress_ref_map, egress_ref_map):
        node_name = node_cr[Y_METADATA][Y_NAME]
        node_platform = node_cr[Y_SPEC].get(TAG_PLATFORM)
        configs = []
        norm_intf_name = if_info.get('interface')
        node_intf_name = if_info.get('nodeInterface')
        intf_res = if_info.get('interfaceResource')
        isLoopback = if_info.get('isLoopback')

        n_intf_tuple = intfutils.get_node_interface_info(norm_intf_name=norm_intf_name, node_cr=node_cr, isLoopback=isLoopback)
        vlan_id = self._add_sub_if_config(cr_obj=cr_obj,
                                          node_name=node_name,
                                          node_platform=node_platform,
                                          intf_name=n_intf_tuple[0],
                                          intf_path=n_intf_tuple[1],
                                          configs=configs,
                                          ingress_ref_map=ingress_ref_map,
                                          egress_ref_map=egress_ref_map,
                                          norm_intf_name=norm_intf_name,
                                          isLoopback=isLoopback)

        sub_intf_name = EosUtils.get_subif_name(ifname=n_intf_tuple[0], subif_index=vlan_id)

        self._add_nw_inst_config(cr_obj=cr_obj,
                                 sub_intf_name=sub_intf_name,
                                 configured_rtr_name=configured_rtr_name,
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
            api_vlanstate.constants.Y_OPERATINGSYSTEM: PLATFORM_EOS,
            api_vlanstate.constants.Y_SUBINTERFACEINDEX: int(vlan_id),
            api_vlanstate.constants.Y_INTERFACERESOURCE: intf_res
        }
        if isLoopback is False:
            rtr_if_info[api_vlanstate.constants.Y_VLANID] = vlan_id

        return rtr_if_info

    def _add_nw_inst_config(self, cr_obj: api_routedintf.RoutedInterface, sub_intf_name, configured_rtr_name, intf_name, vlan_id, configs):
        configs.append(EosUtils.get_router_intf_attachment_config(id=sub_intf_name, intf_name=intf_name, router_name=configured_rtr_name, operation="Update", vlan_id=vlan_id))

    def _add_sub_if_config(self, cr_obj: api_routedintf.RoutedInterface, node_name, node_platform, intf_name,
                           intf_path, configs, ingress_ref_map,
                           egress_ref_map, norm_intf_name, isLoopback=False):
        desc = cr_obj.spec.description if cr_obj.spec.description is not None else cr_obj.metadata.name

        vlan_id = self._get_vlan_id(cr_obj=cr_obj, node_name=node_name, norm_intf_name=norm_intf_name, isLoopback=isLoopback)

        subif_cfg = {
            'index': vlan_id,
            'config': {
                'description': desc,
                'index': vlan_id
            },
            'vlan': {
                'match': {
                    'single-tagged': {
                        'config': {
                            'vlan-id': vlan_id
                        }
                    }
                }
            }
        }

        EosUtils.add_subif_ipv4_config(ip_addresses=cr_obj.spec.ipv4_addresses, subif_cfg=subif_cfg)
        EosUtils.add_subif_ipv6_config(ip_addresses=cr_obj.spec.ipv6_addresses, subif_cfg=subif_cfg)

        configs.append({
            "path": f'{intf_path}.subinterfaces.subinterface{{.index=={vlan_id}}}',
            "config": json.dumps(subif_cfg),
            "operation": "Create"
        })
        # no switchport config on parent port
        configs.append({
            "path": f'{intf_path}.subinterfaces.subinterface{{.index==0}}',
            "config": json.dumps({
                'index': 0,
                'config': {
                    'index': 0
                },
                'ipv4': {
                    'config': {'enabled': True}
                }
            }),
            "operation": "Create"
        })
        return vlan_id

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

    def _add_subif_ipv4_config(self, cr_obj: api_routedintf.RoutedInterface, subif_cfg):
        ip_addresses_conf = EosUtils.build_address_config(ip_addresses=cr_obj.spec.ipv4_addresses)
        if len(ip_addresses_conf) == 0:
            return
        subif_cfg.setdefault('ipv4', {
            'addresses': {
                'address': ip_addresses_conf
            },
            'config': {
                'enabled': True
            }
        })

    def _add_subif_ipv6_config(self, cr_obj: api_routedintf.RoutedInterface, subif_cfg):
        ip_addresses_conf = EosUtils.build_address_config(ip_addresses=cr_obj.spec.ipv6_addresses, isV4=False)
        if len(ip_addresses_conf) == 0:
            return
        subif_cfg.setdefault('ipv6', {
            'addresses': {
                'address': ip_addresses_conf
            },
            'config': {
                'enabled': True
            }
        })
