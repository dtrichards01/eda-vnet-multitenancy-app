from services.intents.common.subifbase import NxosSubIfBase, CR_PREFIX_BRIDGE_INTF, CR_PREFIX_BRIDGE_INTF_UPLINK
from services.intents.common.imports import (
    bridgeinterface as api_bridgeintf,
)


class NxosBaseConfigHandler(NxosSubIfBase):
    def handle_cr(self, cr_obj: api_bridgeintf.BridgeInterface, bd_configured_name, node_cr, intf_infos, ingress_ref_map, egress_ref_map, handle_uplink,
                  bridge_domain_type=None):
        cr_prefix = CR_PREFIX_BRIDGE_INTF
        vlan_id = cr_obj.spec.vlan_id
        vlan_pool = None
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
                                                   split_hor_grp=cr_obj.spec.split_horizon_group)
        return ret_subif_list
