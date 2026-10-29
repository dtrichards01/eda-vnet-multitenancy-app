#!/usr/bin/env python3
# import eda_config as ecfg
from services.intents.common.subifbase import SrlSubIfBase, CR_PREFIX_BRIDGE_INTF, CR_PREFIX_BRIDGE_INTF_UPLINK
from services.intents.common.utils import SrlUtils, SUBIF_IDX_POOL_ANNOTATION
from services.intents.common.imports import (
    bridgeinterface as api_bridgeintf,
)


class Srl24XXConfigHandler(SrlSubIfBase):
    def handle_cr(self, cr_obj: api_bridgeintf.BridgeInterface, bd_configured_name, node_cr, intf_infos, ingress_ref_map, egress_ref_map, handle_uplink,
                  bridge_domain_type=None, config_ns=None, owner_ns=None):
        cr_prefix = CR_PREFIX_BRIDGE_INTF
        vlan_id = cr_obj.spec.vlan_id
        vlan_pool = None

        interface_index_pool_name = None
        if cr_obj.metadata.annotations:
            interface_index_pool_name = cr_obj.metadata.annotations.get(SUBIF_IDX_POOL_ANNOTATION, None)

        if handle_uplink is True:
            cr_prefix = CR_PREFIX_BRIDGE_INTF_UPLINK
            vlan_id = cr_obj.spec.uplink.uplink_vlanid
            vlan_pool = cr_obj.spec.uplink.uplink_vlan_pool

        ret_subif_list = self.create_subif_configs(cr_prefix=cr_prefix,
                                                   handle_uplink=handle_uplink,
                                                   input_cr_name=cr_obj.metadata.name,
                                                   desc=cr_obj.spec.description,
                                                   node_cr=node_cr,
                                                   intf_infos=intf_infos,
                                                   bridge_domain=bd_configured_name,
                                                   vlan_id=vlan_id,
                                                   vlan_pool=vlan_pool,
                                                   ingress_ref_map=ingress_ref_map,
                                                   egress_ref_map=egress_ref_map,
                                                   mac_dd_action=cr_obj.spec.mac_duplication_detection_action,
                                                   l2_mtu=cr_obj.spec.l2_mtu,
                                                   split_hor_grp=cr_obj.spec.split_horizon_group,
                                                   interface_index_pool_name=interface_index_pool_name,
                                                   config_ns=config_ns,
                                                   owner_ns=owner_ns)
        return ret_subif_list

    def add_ingress_egress_config(self, ingress_ref_map, egress_ref_map, node_if_name, subif_index, configs, node_platform):
        SrlUtils.add_ingress_egress_config_24xx(configs=configs,
                                                node_if_name=node_if_name,
                                                subif_index=subif_index,
                                                node_platform=node_platform,
                                                ingress_ref_map=ingress_ref_map,
                                                egress_ref_map=egress_ref_map)
