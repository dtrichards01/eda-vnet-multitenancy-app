#!/usr/bin/env python3
import json

import eda_common as eda
import utils.schema as s
from common.metadata import Y_METADATA, Y_NAME
from common.constants import DEFAULT_VXLAN_IF_INDEX
from services.intents.common.utils import SrlUtils, EdaUtils
from services.intents.bridgedomaindeployment import handlers as bd_deploy_handlers

from services.intents.common.imports import (
    bridgedomaininterconnect as api_bdintc,
    bridgedomain as api_bd,
    bridgedomainstate as api_bdstate,
)


class SrlBaseConfigHandler:
    def handle_cr(self, cr_obj: api_bdintc.BridgeDomainInterconnect, node_cr, bd_cr_obj: api_bd.BridgeDomain, bd_state_obj: api_bdstate.BridgeDomainState, interconnect_allocations: dict):
        """Generate SRL configuration for BridgeDomainInterconnect.

        This generates the complete network instance configuration using the same logic as bridgedomaindeployment,
        including protocols, BGP-EVPN, bridge table, and L2 proxy ARP/ND.

        Args:
            cr_obj: BridgeDomainInterconnect CR object
            node_cr: Node CR dict
            bd_cr_obj: BridgeDomain CR object (from target namespace)
            bd_state_obj: BridgeDomainState CR object (from target namespace)
            interconnect_allocations: Allocations for interconnect-specific resources
        """
        node_name = node_cr[Y_METADATA][Y_NAME]
        configs = []

        configured_name = EdaUtils.get_bridge_domain_configured_name(bd_cr_obj=bd_cr_obj)
        bd_allocations = {
            'evi': bd_state_obj.spec.evi,
            'vni': bd_state_obj.spec.vni,
            'tunnelIndex': bd_state_obj.spec.tunnel_index,
            'importTarget': bd_state_obj.spec.import_target,
            'exportTarget': bd_state_obj.spec.export_target,
        }

        # Get the correct version-specific handler from bridgedomaindeployment
        bd_deploy_handler = bd_deploy_handlers.get_config_handler(node_cr)
        if not bd_deploy_handler:
            raise Exception(f"No config handler found for node {node_name}")

        bd_deploy_handler.add_bridgedomain_configs(bd_cr_obj=bd_cr_obj,
                                                   node_name=node_name,
                                                   configs=configs,
                                                   allocations=bd_allocations,
                                                   deployment_type=bd_cr_obj.spec.type,
                                                   is_dc_deployment=True)

        self._add_interconnect_config(
            intc_cr_obj=cr_obj,
            bd_cr_obj=bd_cr_obj,
            bd_state_obj=bd_state_obj,
            interconnect_allocations=interconnect_allocations,
            configs=configs,
            configured_name=configured_name,
        )
        eda.update_cr(
            schema=s.CONFIG_SCHEMA,
            name=f'bdinterconnect-{cr_obj.metadata.name}-{node_name}',
            spec={'node-endpoint': node_name, 'configs': configs}
        )

    # method to add interconnect configuration (BGP instance 2)
    def _add_interconnect_config(
        self,
        intc_cr_obj: api_bdintc.BridgeDomainInterconnect,
        bd_cr_obj: api_bd.BridgeDomain,
        bd_state_obj: api_bdstate.BridgeDomainState,
        interconnect_allocations: dict,
        configs: list,
        configured_name: str,
    ):
        path = f'.network-instance{{.name=="{configured_name}"}}'
        path_config = None
        for cfg in configs:
            if cfg['path'] == path:
                path_config = cfg
                break
        if not path_config:
            raise Exception(f"Network instance configuration not found for bridge domain {configured_name}")
        bd_ni_config = json.loads(path_config['config']) if path_config else {}

        bgp_instance_id = 2
        control_plane = intc_cr_obj.spec.interconnect_bgp_instance.control_plane
        encapsulation = intc_cr_obj.spec.interconnect_bgp_instance.encapsulation
        interconnect_bgp_allocations = interconnect_allocations.get(
            api_bdintc.constants.Y_INTERCONNECTBGPINSTANCE, {})
        route_distinguisher = interconnect_bgp_allocations.get(
            api_bdintc.constants.Y_ROUTEDISTINGUISHER)
        if control_plane == api_bdintc.ENUM_BRIDGEDOMAININTERCONNECTBGPSERVICEINSTANCE_CONTROL_PLANE_EVPN:
            bgp_evpn_inst_cfg = {
                'id': bgp_instance_id,
                'ecmp': 8,
                'evi': interconnect_allocations.get(api_bdstate.constants.Y_EVI),
                'multi-homing-mode': 'network',
                'routes': {
                    'bridge-table': {
                        'mac-ip': {
                            'advertise': True
                        },
                        'inclusive-mcast': {
                            'advertise': True
                        }
                    }
                }
            }
            bgp_vpn_inst_cfg = {
                'id': bgp_instance_id,
            }
            if route_distinguisher is not None:
                bgp_vpn_inst_cfg['route-distinguisher'] = {
                    'rd': f'{route_distinguisher.administrator}:{route_distinguisher.assigned_number}'
                }
            if intc_cr_obj.spec.interconnect_bgp_instance.import_target is not None:
                route_target_cfg = bgp_vpn_inst_cfg.setdefault('route-target', {})
                route_target_cfg['import-rt'] = intc_cr_obj.spec.interconnect_bgp_instance.import_target
            if intc_cr_obj.spec.interconnect_bgp_instance.export_target is not None:
                route_target_cfg = bgp_vpn_inst_cfg.setdefault('route-target', {})
                route_target_cfg['export-rt'] = intc_cr_obj.spec.interconnect_bgp_instance.export_target
            if intc_cr_obj.spec.interconnect_bgp_instance.import_policy is not None:
                bgp_vpn_inst_cfg['import-policy'] = [intc_cr_obj.spec.interconnect_bgp_instance.import_policy]
            if intc_cr_obj.spec.interconnect_bgp_instance.export_policy is not None:
                bgp_vpn_inst_cfg['export-policy'] = [intc_cr_obj.spec.interconnect_bgp_instance.export_policy]

            if encapsulation == api_bdintc.ENUM_BRIDGEDOMAININTERCONNECTBGPSERVICEINSTANCE_ENCAPSULATION_VXLAN:
                tunnel_index = interconnect_allocations.get(api_bdstate.constants.Y_TUNNELINDEX)
                vni = interconnect_allocations.get(api_bdstate.constants.Y_VNI)
                tunnel_interface = f'vxlan{DEFAULT_VXLAN_IF_INDEX}.{tunnel_index}'
                configs.append(SrlUtils.get_vxlan_if_config(tunnel_index=tunnel_index, vni=vni, type='bridged'))
                vxlan_interfaces = bd_ni_config.setdefault('vxlan-interface', [])
                vxlan_interfaces.append({'name': tunnel_interface})
                bgp_evpn_inst_cfg['vxlan-interface'] = tunnel_interface

            elif encapsulation == api_bdintc.ENUM_BRIDGEDOMAININTERCONNECTBGPSERVICEINSTANCE_ENCAPSULATION_MPLS:
                configs += SrlUtils.get_mpls_service_dynamic_label_block_config()
                mpls_cfg = {}
                if intc_cr_obj.spec.interconnect_bgp_instance.mpls is not None:
                    if intc_cr_obj.spec.interconnect_bgp_instance.mpls.allowed_tunnel_types is not None and len(intc_cr_obj.spec.interconnect_bgp_instance.mpls.allowed_tunnel_types) > 0:
                        mpls_cfg['next-hop-resolution'] = {
                            'allowed-tunnel-types': [SrlUtils.get_tunnel_type_name(tunnel_type) for tunnel_type in intc_cr_obj.spec.interconnect_bgp_instance.mpls.allowed_tunnel_types]
                        }
                    if intc_cr_obj.spec.interconnect_bgp_instance.mpls.control_word is not None:
                        mpls_cfg['control-word'] = intc_cr_obj.spec.interconnect_bgp_instance.mpls.control_word
                bgp_evpn_inst_cfg['mpls'] = mpls_cfg
                bgp_evpn_inst_cfg['encapsulation-type'] = 'mpls'

            if route_distinguisher is not None:
                inclusive_mcast_cfg = bgp_evpn_inst_cfg['routes']['bridge-table']['inclusive-mcast']
                inclusive_mcast_cfg['originating-ip'] = route_distinguisher.administrator

            protocols_cfg = bd_ni_config.setdefault('protocols', {})
            bgp_evpn_cfg = protocols_cfg.setdefault('bgp-evpn', {})
            bgp_evpn_instances = bgp_evpn_cfg.setdefault('bgp-instance', [])
            bgp_vpn_cfg = protocols_cfg.setdefault('bgp-vpn', {})
            bgp_vpn_instances = bgp_vpn_cfg.setdefault('bgp-instance', [])

            primary_bgp_allocations = interconnect_allocations.get(
                api_bdintc.constants.Y_PRIMARYBGPINSTANCE, {})
            primary_route_distinguisher = primary_bgp_allocations.get(
                api_bdintc.constants.Y_ROUTEDISTINGUISHER)
            if primary_route_distinguisher is not None:
                for bgp_evpn_instance in bgp_evpn_instances:
                    if bgp_evpn_instance.get('id') == 1:
                        inclusive_mcast_cfg = bgp_evpn_instance['routes']['bridge-table']['inclusive-mcast']
                        inclusive_mcast_cfg['originating-ip'] = primary_route_distinguisher.administrator
                        break
                for bgp_vpn_instance in bgp_vpn_instances:
                    if bgp_vpn_instance.get('id') == 1:
                        bgp_vpn_instance['route-distinguisher'] = {
                            'rd': (
                                f'{primary_route_distinguisher.administrator}:'
                                f'{primary_route_distinguisher.assigned_number}'
                            )
                        }
                        break

            bgp_evpn_instances.append(bgp_evpn_inst_cfg)
            bgp_vpn_instances.append(bgp_vpn_inst_cfg)
            path_config['config'] = json.dumps(bd_ni_config)
