#!/usr/bin/env python3
import eda_config as ecfg
import eda_common as eda
from utils.schema import CONFIG_SCHEMA
import utils.exceptions as e
import json
from common.constants import PLATFORM_NXOS, TAG_PLATFORM
from services.intents.common.utils import NxosUtils
from services.intents.common.imports import (
    irbinterface as api_irbintf,
    vlanstate as api_vlanstate,
    bridgeinterfacestate as api_bridgeintfstate,
    Y_METADATA,
    Y_NAME,
    Y_SPEC,
)


class NxosBaseConfigHandler:
    def handle_cr(self, cr_obj: api_irbintf.IRBInterface, node_cr, ingress_ref_map, egress_ref_map, v4_addrs, v6_addrs,
                  bd_configured_name, rtr_configured_name, bd_type):
        node_name = node_cr[Y_METADATA][Y_NAME]
        node_platform = node_cr[Y_SPEC].get(TAG_PLATFORM)
        configs = []

        # we need vlan-id from vlan associcated with bridgedomain for NXOS deployment
        # Vlans are global config on NXOS and l2-domain for NXOS node.
        # NXOS only support 1 vlan per bridge domain.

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
            raise e.InvalidInput('multiple vlans are not supported for bridge domain for NXOS platform')

        irb_name = f'vlan{list(vlan_ids)[0]}'
        self._add_irb_config(cr_obj=cr_obj,
                             irb_name=irb_name,
                             vlanId=list(vlan_ids)[0],
                             node_name=node_name,
                             node_platform=node_platform,
                             configs=configs,
                             ingress_ref_map=ingress_ref_map,
                             egress_ref_map=egress_ref_map,
                             v4_addrs=v4_addrs,
                             v6_addrs=v6_addrs,
                             bd_configured_name=bd_configured_name,
                             rtr_configured_name=rtr_configured_name)
        irb_ref_path = f"/System/intf-items/svi-items/If-list[id='{irb_name}']"
        configs.append(NxosUtils.get_router_intf_attachment_config(ref_path=irb_ref_path, router_name=cr_obj.spec.router))

        # create node config cr
        eda.update_cr(schema=CONFIG_SCHEMA,
                      name=f'irbif-{cr_obj.metadata.name}-{node_name}',
                      spec={'node-endpoint': node_name, 'configs': configs})

        node_irb_info = {
            api_irbintf.constants.Y_NODE: node_name,
            api_irbintf.constants.Y_NODEINTERFACE: irb_name,
            api_irbintf.constants.Y_OPERATINGSYSTEM: PLATFORM_NXOS
        }
        if len(v4_addrs) > 0:
            node_irb_info[api_irbintf.constants.Y_IPV4ADDRESSES] = [{api_irbintf.constants.Y_IPPREFIX: addr.ip_prefix.lower(), api_irbintf.constants.Y_PRIMARY: addr.primary if addr.primary is not None else False} for addr in v4_addrs]
        if len(v6_addrs) > 0:
            node_irb_info[api_irbintf.constants.Y_IPV6ADDRESSES] = [{api_irbintf.constants.Y_IPPREFIX: addr.ip_prefix.lower(), api_irbintf.constants.Y_PRIMARY: addr.primary if addr.primary is not None else False} for addr in v6_addrs]

        return node_irb_info

    def _add_irb_config(self, cr_obj: api_irbintf.IRBInterface, irb_name, vlanId, node_name, node_platform, configs, ingress_ref_map, egress_ref_map,
                        v4_addrs, v6_addrs, bd_configured_name, rtr_configured_name):
        """
        interface Vlan304
            description vnet2-irb4-desc
            no shutdown
            vrf member vnet2-rtr1
            no ip redirects
            ip address 19.3.3.1/24
            ip address 20.3.3.1/24 secondary
            ipv6 address fc00:19::1/120
            ipv6 address fc00:20::1/120
        """
        desc = cr_obj.spec.description if cr_obj.spec.description is not None else cr_obj.metadata.name
        irb_if_cfg = {
            'id': irb_name,
            'descr': desc,
            'vlanId': vlanId,
            'adminSt': 'up',
            'rtvrfMbr-items': {
                'tDn': f"/System/inst-items/Inst-list[name='{rtr_configured_name}']"
            }
        }
        configs.append({
            'path': f'.System.intf-items.svi-items.If-list{{.id=="{irb_name}"}}',
            'config': json.dumps(irb_if_cfg),
            'operation': 'Create'
        })

        ipv4_addrs_cfg, v4_networks = NxosUtils.build_address_config(ip_addresses=v4_addrs, tag=vlanId)
        if len(ipv4_addrs_cfg) > 0:
            v4_cfg = {
                'id': irb_name,
                'addr-items': {
                    'Addr-list': ipv4_addrs_cfg
                }
            }

            configs.append({
                'path': f'.System.ipv4-items.inst-items.dom-items.Dom-list{{.name=="{rtr_configured_name}"}}',
                'config': json.dumps({'name': rtr_configured_name}),
                'operation': 'Create'
            })
            configs.append({
                'path': f'.System.ipv4-items.inst-items.dom-items.Dom-list{{.name=="{rtr_configured_name}"}}.if-items.If-list{{.id=="{irb_name}"}}',
                'config': json.dumps(v4_cfg),
                'operation': 'Create'
            })

            # add sub-network to address family to advertise
            configs.append({
                "path": f'.System.bgp-items.inst-items.dom-items.Dom-list{{.name=="{rtr_configured_name}"}}.af-items.DomAf-list{{.type=="ipv4-ucast"}}',
                "config": json.dumps({
                    'prefix-items': {
                        'AdvPrefix-list': v4_networks
                    }
                }),
                "operation": "Update"})

        ipv6_addrs_cfg, v6_networks = NxosUtils.build_address_config(ip_addresses=v6_addrs, tag=vlanId, isV4=False)

        if len(ipv6_addrs_cfg) > 0:
            v6_cfg = {
                'id': irb_name,
                'addr-items': {
                    'Addr-list': ipv6_addrs_cfg
                }
            }
            configs.append({
                'path': f'.System.ipv6-items.inst-items.dom-items.Dom-list{{.name=="{rtr_configured_name}"}}',
                'config': json.dumps({'name': rtr_configured_name}),
                'operation': 'Create'
            })
            configs.append({
                'path': f'.System.ipv6-items.inst-items.dom-items.Dom-list{{.name=="{rtr_configured_name}"}}.if-items.If-list{{.id=="{irb_name}"}}',
                'config': json.dumps(v6_cfg),
                'operation': 'Create'
            })

            # add sub-network to address family to advertise
            configs.append({
                "path": f'.System.bgp-items.inst-items.dom-items.Dom-list{{.name=="{rtr_configured_name}"}}.af-items.DomAf-list{{.type=="ipv6-ucast"}}',
                "config": json.dumps({
                    'prefix-items': {
                        'AdvPrefix-list': v6_networks
                    }
                }),
                "operation": "Update"})
