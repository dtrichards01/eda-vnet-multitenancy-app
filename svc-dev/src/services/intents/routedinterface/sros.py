#!/usr/bin/env python3
import eda_config as ecfg
import eda_common as eda
from utils.schema import CONFIG_SCHEMA
import utils.exceptions as e
import json
import utils.interface as intfutils
from services.intents.common.utils import SrosUtils, EdaUtils
from common.constants import PLATFORM_SROS, SCOPE_GLOBAL
from utils.log import log_msg
from services.intents.common.imports import (
    routedinterface as api_routedintf,
    vlanstate as api_vlanstate,
    filter as api_filter,
    Y_METADATA,
    Y_NAME,
)


class SrosBase:
    def handle_cr(self, cr_obj: api_routedintf.RoutedInterface, configured_rtr_name, node_cr, if_info, ingress_ref_map, egress_ref_map):
        node_name = node_cr[Y_METADATA][Y_NAME]
        configs = []
        norm_intf_name = if_info.get('interface')
        node_intf_name = if_info.get('nodeInterface')
        intf_res = if_info.get('interfaceResource')
        isLoopback = if_info.get('isLoopback')

        n_intf_tuple = intfutils.get_node_interface_info(norm_intf_name=norm_intf_name, node_cr=node_cr)
        vlan_id, node_subintf_name = self._add_sub_if_config(rif_obj=cr_obj,
                                                             node_name=node_name,
                                                             intf_name=n_intf_tuple[0],
                                                             configs=configs,
                                                             ingress_ref_map=ingress_ref_map,
                                                             egress_ref_map=egress_ref_map,
                                                             norm_intf_name=norm_intf_name,
                                                             isLoopback=isLoopback,
                                                             configured_rtr_name=configured_rtr_name,
                                                             )
        # create node config cr
        eda.update_cr(schema=CONFIG_SCHEMA,
                      name=f'rtrif-{cr_obj.metadata.name}-{node_name}',
                      spec={'node-endpoint': node_name, 'configs': configs})

        rtr_if_info = {
            api_vlanstate.constants.Y_INTERFACE: norm_intf_name,
            api_vlanstate.constants.Y_NODEINTERFACE: node_intf_name,
            api_vlanstate.constants.Y_NODESUBINTERFACE: node_subintf_name,
            api_vlanstate.constants.Y_NODE: node_name,
            api_vlanstate.constants.Y_OPERATINGSYSTEM: PLATFORM_SROS,
            api_vlanstate.constants.Y_INTERFACERESOURCE: intf_res
        }
        if isLoopback is False:
            rtr_if_info[api_vlanstate.constants.Y_VLANID] = vlan_id
        return rtr_if_info

    def _add_sub_if_config(self, rif_obj: api_routedintf.RoutedInterface, node_name, intf_name,
                           configs, ingress_ref_map, egress_ref_map, norm_intf_name,
                           configured_rtr_name, isLoopback=False):

        node_subintf_name = rif_obj.metadata.name
        desc = rif_obj.spec.description if rif_obj.spec.description is not None else rif_obj.metadata.name
        intf_cfg = {
            'interface-name': node_subintf_name,
            'description': desc,
        }
        vlan_id = ""

        if isLoopback is False:
            sap_config = {
                'admin-state': 'enable',
            }
            vlan_id, cp_config_entry = self._add_vlan_config(rif_obj=rif_obj, intf_name=intf_name, node_name=node_name, sap_config=sap_config, norm_intf_name=norm_intf_name)
            if cp_config_entry is not None:
                configs.append(cp_config_entry)
            self.add_ingress_egress_config(ingress_ref_map=ingress_ref_map,
                                           egress_ref_map=egress_ref_map,
                                           configs=configs,
                                           router_name=configured_rtr_name,
                                           sap_id=sap_config['sap-id'],
                                           interface_name=rif_obj.metadata.name)
            intf_cfg['sap'] = [sap_config]
            if rif_obj.spec.ip_mtu:
                intf_cfg['ip-mtu'] = rif_obj.spec.ip_mtu
        else:
            intf_cfg['loopback'] = True

        SrosUtils.get_subif_ipv4_config(v4_addresses=rif_obj.spec.ipv4_addresses,
                                        bfd_obj=rif_obj.spec.bfd,
                                        l3proxyarpnd_obj=rif_obj.spec.l3_proxy_arpnd,
                                        hostroute_obj=rif_obj.spec.host_route_populate,
                                        v4_params=rif_obj.spec.ipv4,
                                        subif_cfg=intf_cfg)
        SrosUtils.get_subif_ipv6_config(v6_addresses=rif_obj.spec.ipv6_addresses,
                                        bfd_obj=rif_obj.spec.bfd,
                                        l3proxyarpnd_obj=rif_obj.spec.l3_proxy_arpnd,
                                        hostroute_obj=rif_obj.spec.host_route_populate,
                                        v6_params=rif_obj.spec.ipv6,
                                        subif_cfg=intf_cfg)
        self._add_vprn_config(rif_obj=rif_obj, configs=configs, intf_cfg=intf_cfg, configured_rtr_name=configured_rtr_name)
        return vlan_id, node_subintf_name

    def _add_vlan_config(self, rif_obj: api_routedintf.RoutedInterface, intf_name, node_name, sap_config, norm_intf_name):   # pragma: no cover
        vlan_id = rif_obj.spec.vlan_id
        if vlan_id == 'pool':
            vlan_pool_obj = ecfg.Pool(name=rif_obj.spec.vlan_pool, scope=SCOPE_GLOBAL, type=ecfg.Pool.TYPE_INDEX)
            vlan_id = str(vlan_pool_obj.alloc(f'rif-{rif_obj.metadata.name}'))
            log_msg(f'Got VLAN allocation for {node_name}-{norm_intf_name}: {vlan_id}')

        cp_config_entry, _ = SrosUtils.set_sap_id(vlan_id, intf_name, node_name, f'rif-{rif_obj.metadata.name}', sap_config)
        return vlan_id, cp_config_entry

    def _add_vprn_config(self, rif_obj: api_routedintf.RoutedInterface, configs, intf_cfg, configured_rtr_name):
        vprn_cfg = {
            'interface': [intf_cfg]
        }

        rtr_adv_cfg = SrosUtils.build_ipv6_router_adv_config(rif_obj.spec.ipv6)
        if len(rtr_adv_cfg) > 0:
            rtr_adv_cfg['ip-int-name'] = rif_obj.metadata.name
            vprn_cfg['ipv6'] = {'router-advertisement': {
                'interface': [rtr_adv_cfg]
            }}

        configs.append({
            "path": f'.configure.service.vprn{{.service-name=="{configured_rtr_name}"}}',
            "config": json.dumps(vprn_cfg),
            "operation": "Update"
        })

    def add_ingress_egress_config(self, ingress_ref_map, egress_ref_map, router_name, sap_id, interface_name, configs):
        if EdaUtils.contains_filter_type(ingress_ref_map=ingress_ref_map, egress_ref_map=egress_ref_map, filter_type=api_filter.ENUM_ENTRY_TYPE_MAC):
            raise e.InvalidInput('MAC Filter reference at RoutedInterface is not supported on SROS platforms')

        path = f'.configure.service.vprn{{.service-name=="{router_name}"}}.interface{{.interface-name=="{interface_name}"}}.sap{{.sap-id=="{sap_id}"}}'
        SrosUtils.add_ingress_egress_config(configs=configs,
                                            path=path,
                                            ingress_ref_map=ingress_ref_map,
                                            egress_ref_map=egress_ref_map)


class Sros23XXConfigHandler(SrosBase):
    pass
