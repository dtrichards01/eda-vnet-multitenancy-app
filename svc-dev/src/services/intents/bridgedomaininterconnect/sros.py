#!/usr/bin/env python3
import json

import eda_common as eda
import utils.schema as s
from common.metadata import Y_METADATA, Y_NAME
from services.intents.common.utils import SrosUtils, EdaUtils
from services.intents.bridgedomaindeployment import handlers as bd_deploy_handlers

from services.intents.common.imports import (
    bridgedomaininterconnect as api_bdintc,
    bridgedomain as api_bd,
    bridgedomainstate as api_bdstate,
)


class SrosBaseConfigHandler:
    def handle_cr(self, cr_obj: api_bdintc.BridgeDomainInterconnect, node_cr, bd_cr_obj: api_bd.BridgeDomain, bd_state_obj: api_bdstate.BridgeDomainState, interconnect_allocations: dict):
        """Generate SROS configuration for BridgeDomainInterconnect.

        This generates the complete VPLS configuration using the same logic as bridgedomaindeployment,
        including protocols, BGP-EVPN, FDB, and L2 proxy ARP/ND.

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

    def _add_interconnect_config(
            self,
            intc_cr_obj: api_bdintc.BridgeDomainInterconnect,
            bd_cr_obj: api_bd.BridgeDomain,
            bd_state_obj: api_bdstate.BridgeDomainState,
            interconnect_allocations: dict,
            configs: list,
            configured_name: str):
        path = f'.configure.service.vpls{{.service-name=="{configured_name}"}}'
        path_config = None
        for cfg in configs:
            if cfg['path'] == path:
                path_config = cfg
                break
        if not path_config:
            raise Exception(f"vpls service configuration not found for bridge domain {configured_name}")
        vpls_config = json.loads(path_config['config']) if path_config else {}
        control_plane = intc_cr_obj.spec.interconnect_bgp_instance.control_plane
        encapsulation = intc_cr_obj.spec.interconnect_bgp_instance.encapsulation
        interconnect_bgp_allocations = interconnect_allocations.get(
            api_bdintc.constants.Y_INTERCONNECTBGPINSTANCE, {})
        route_distinguisher = interconnect_bgp_allocations.get(
            api_bdintc.constants.Y_ROUTEDISTINGUISHER)
        bgp_instance_id = 2

        if control_plane == api_bdintc.ENUM_BRIDGEDOMAININTERCONNECTBGPSERVICEINSTANCE_CONTROL_PLANE_EVPN:
            route_distinguisher_value = 'auto-rd'
            if route_distinguisher is not None:
                route_distinguisher_value = (
                    f'{route_distinguisher.administrator}:{route_distinguisher.assigned_number}'
                )
            bgp_vpn_inst_cfg = {
                'bgp-instance': bgp_instance_id,
                'route-distinguisher': route_distinguisher_value,
            }
            if intc_cr_obj.spec.interconnect_bgp_instance.import_target is not None:
                route_target_cfg = bgp_vpn_inst_cfg.setdefault('route-target', {})
                route_target_cfg['import'] = intc_cr_obj.spec.interconnect_bgp_instance.import_target
            if intc_cr_obj.spec.interconnect_bgp_instance.export_target is not None:
                route_target_cfg = bgp_vpn_inst_cfg.setdefault('route-target', {})
                route_target_cfg['export'] = intc_cr_obj.spec.interconnect_bgp_instance.export_target
            if intc_cr_obj.spec.interconnect_bgp_instance.import_policy is not None:
                bgp_vpn_inst_cfg['vsi-import'] = [intc_cr_obj.spec.interconnect_bgp_instance.import_policy]
            if intc_cr_obj.spec.interconnect_bgp_instance.export_policy is not None:
                bgp_vpn_inst_cfg['vsi-export'] = [intc_cr_obj.spec.interconnect_bgp_instance.export_policy]

            bgp_instances = vpls_config.setdefault('bgp', [])
            primary_bgp_allocations = interconnect_allocations.get(
                api_bdintc.constants.Y_PRIMARYBGPINSTANCE, {})
            primary_route_distinguisher = primary_bgp_allocations.get(
                api_bdintc.constants.Y_ROUTEDISTINGUISHER)
            if primary_route_distinguisher is not None:
                for bgp_instance in bgp_instances:
                    if bgp_instance.get('bgp-instance') == 1:
                        bgp_instance['route-distinguisher'] = (
                            f'{primary_route_distinguisher.administrator}:'
                            f'{primary_route_distinguisher.assigned_number}'
                        )
                        break
            bgp_instances.append(bgp_vpn_inst_cfg)
            bgp_evpn_cfg = vpls_config.setdefault('bgp-evpn', {})
            if route_distinguisher is not None:
                bgp_evpn_cfg['incl-mcast-orig-ip'] = route_distinguisher.administrator
            _inst_cfg = {
                'bgp-instance': bgp_instance_id,
                'ecmp': 8,
                'mh-mode': 'network',
                'admin-state': 'enable'
            }

            if encapsulation == api_bdintc.ENUM_BRIDGEDOMAININTERCONNECTBGPSERVICEINSTANCE_ENCAPSULATION_VXLAN:
                vni = interconnect_allocations.get(api_bdstate.constants.Y_VNI)
                # create vxlan vni for bgp instance 2
                vxlan_vni_cfg = {
                    'vxlan-instance': bgp_instance_id,
                    'vni': vni
                }
                _inst_cfg['routes'] = {
                    'auto-disc': {
                        'advertise': True
                    }
                }
                # vpls_config['vxlan'] is a dict with 'instance' key containing a list
                vxlan_cfg = vpls_config.setdefault('vxlan', {'instance': []})
                vxlan_cfg['instance'].append(vxlan_vni_cfg)
                # add vxlan instance to bgp-evpn instance 2
                _inst_cfg['vxlan-instance'] = bgp_instance_id
                evpn_vxlan_instances = bgp_evpn_cfg.setdefault('vxlan', [])
                evpn_vxlan_instances.append(_inst_cfg)

            elif encapsulation == api_bdintc.ENUM_BRIDGEDOMAININTERCONNECTBGPSERVICEINSTANCE_ENCAPSULATION_MPLS:
                _inst_cfg['force-vc-forwarding'] = 'vlan'
                if intc_cr_obj.spec.interconnect_bgp_instance.mpls:
                    if intc_cr_obj.spec.interconnect_bgp_instance.mpls.allowed_tunnel_types:
                        resolution_filter = {}
                        for tunnel_type in intc_cr_obj.spec.interconnect_bgp_instance.mpls.allowed_tunnel_types:
                            resolution_filter[SrosUtils.get_tunnel_type_name(tunnel_type)] = True
                        _inst_cfg['auto-bind-tunnel'] = {
                            'ecmp': 8,
                            'resolution': 'filter',
                            'resolution-filter': resolution_filter
                        }
                    if intc_cr_obj.spec.interconnect_bgp_instance.mpls.control_word:
                        _inst_cfg['control-word'] = intc_cr_obj.spec.interconnect_bgp_instance.mpls.control_word

                    evpn_mpls_instances = bgp_evpn_cfg.setdefault('mpls', [])
                    evpn_mpls_instances.append(_inst_cfg)
            path_config['config'] = json.dumps(vpls_config)
