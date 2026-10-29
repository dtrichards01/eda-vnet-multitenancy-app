#!/usr/bin/env python3
import eda_config as ecfg
import eda_common as eda
from utils.schema import CONFIG_SCHEMA
import utils.exceptions as e
import json
from common.constants import PLATFORM_EOS, TAG_PLATFORM
from services.intents.common.utils import EosUtils
from utils.log import log_msg
from services.intents.common.imports import (
    irbinterface as api_irbintf,
    vlanstate as api_vlanstate,
    bridgeinterfacestate as api_bridgeintfstate,
    Y_METADATA,
    Y_NAME,
    Y_SPEC,
)


class EosBaseConfigHandler:
    def handle_cr(self, cr_obj: api_irbintf.IRBInterface, node_cr, ingress_ref_map, egress_ref_map, v4_addrs, v6_addrs,
                  bd_configured_name, rtr_configured_name, bd_type):
        node_name = node_cr[Y_METADATA][Y_NAME]
        node_platform = node_cr[Y_SPEC].get(TAG_PLATFORM)
        configs = []

        # we need vlan-id from vlan associcated with bridgedomain for EOS deployment
        # Vlans are global config on EOS and l2-domain for EOS node.
        # EOS only support 1 vlan per bridge domain.

        selector = set()
        selector.add(f'spec.bridgeDomain={cr_obj.spec.bridge_domain}')
        vlan_ids = set()
        for vlan_state_cr in ecfg.list_crs(schema=api_vlanstate.VLANSTATE_SCHEMA, filter=list(selector)):
            vlan_state_obj = api_vlanstate.VLANState.from_input(vlan_state_cr)
            if vlan_state_obj.spec.subinterfaces and len(vlan_state_obj.spec.subinterfaces) > 0:
                for sub_if in vlan_state_obj.spec.subinterfaces:
                    if sub_if.node == node_name:
                        vlan_ids.add(sub_if.vlan_id)

        for bif_state_cr in ecfg.list_crs(schema=api_bridgeintfstate.BRIDGEINTERFACESTATE_SCHEMA, filter=list(selector)):
            bif_state_obj = api_bridgeintfstate.BridgeInterfaceState.from_input(bif_state_cr)
            if bif_state_obj.spec.subinterfaces and len(bif_state_obj.spec.subinterfaces) > 0:
                for sub_if in bif_state_obj.spec.subinterfaces:
                    if sub_if.node == node_name:
                        vlan_ids.add(sub_if.vlan_id)

        if len(vlan_ids) > 1:
            raise e.InvalidInput('multiple vlans are not supported for bridge domain for EOS platform')

        irb_name = f'Vlan{list(vlan_ids)[0]}'
        self._add_irb_config(cr_obj=cr_obj,
                             irb_name=irb_name,
                             node_name=node_name,
                             node_platform=node_platform,
                             configs=configs,
                             ingress_ref_map=ingress_ref_map,
                             egress_ref_map=egress_ref_map,
                             v4_addrs=v4_addrs,
                             v6_addrs=v6_addrs,
                             bd_configured_name=bd_configured_name,
                             rtr_configured_name=rtr_configured_name)

        configs.append(EosUtils.get_router_intf_attachment_config(id=irb_name, intf_name=irb_name, router_name=cr_obj.spec.router, operation="Update"))

        # create node config cr
        eda.update_cr(schema=CONFIG_SCHEMA,
                      name=f'irbif-{cr_obj.metadata.name}-{node_name}',
                      spec={'node-endpoint': node_name, 'configs': configs})

        node_irb_info = {
            api_irbintf.constants.Y_NODE: node_name,
            api_irbintf.constants.Y_NODEINTERFACE: irb_name,
            api_irbintf.constants.Y_OPERATINGSYSTEM: PLATFORM_EOS
        }
        if len(v4_addrs) > 0:
            node_irb_info[api_irbintf.constants.Y_IPV4ADDRESSES] = [{api_irbintf.constants.Y_IPPREFIX: addr.ip_prefix.lower(), api_irbintf.constants.Y_PRIMARY: addr.primary if addr.primary is not None else False} for addr in v4_addrs]
        if len(v6_addrs) > 0:
            node_irb_info[api_irbintf.constants.Y_IPV6ADDRESSES] = [{api_irbintf.constants.Y_IPPREFIX: addr.ip_prefix.lower(), api_irbintf.constants.Y_PRIMARY: addr.primary if addr.primary is not None else False} for addr in v6_addrs]

        return node_irb_info

    def _add_irb_config(self, cr_obj: api_irbintf.IRBInterface, irb_name, node_name, node_platform, configs, ingress_ref_map, egress_ref_map,
                        v4_addrs, v6_addrs, bd_configured_name, rtr_configured_name):
        irb_cfg = {}
        desc = cr_obj.spec.description if cr_obj.spec.description is not None else cr_obj.metadata.name
        routed_vlan_cfg = {
            'config': {
                'vlan': irb_name
            }
        }

        EosUtils.add_subif_ipv4_config(ip_addresses=v4_addrs, subif_cfg=routed_vlan_cfg)
        EosUtils.add_subif_ipv6_config(ip_addresses=v6_addrs, subif_cfg=routed_vlan_cfg)

        irb_if_cfg = {
            'name': irb_name,
            'config': {
                'description': desc,
                'name': irb_name,
                'type': 'l3ipvlan'
            },
            'routed-vlan': routed_vlan_cfg
        }

        log_msg(f'irb_cfg:  \n{json.dumps(irb_cfg)}')

        configs.append({
            'path': f'.interfaces.interface{{.name=="{irb_name}"}}',
            'config': json.dumps(irb_if_cfg),
            'operation': 'Create'
        })
