#!/usr/bin/env python3
import json

import eda_common as eda
import utils.schema as s
import utils.exceptions as e
from common.metadata import Y_METADATA, Y_NAME
from common.constants import DEFAULT_VXLAN_IF_INDEX
from services.intents.common.utils import (
    SrlUtils,
    EdaUtils,
    DCIInfo,
    BGP_INSTANCE_ID_2,
    DEFAULT_ECMP
)
from services.intents.routerdeployment import handlers as rtr_deploy_handlers

from services.intents.common.imports import (
    routerinterconnect as api_rtrintc,
    router as api_rtr,
    routerstate as api_rtrstate,
)


class SrlBaseConfigHandler:
    def handle_cr(self, cr_obj: api_rtrintc.RouterInterconnect, node_cr, rtr_cr_obj: api_rtr.Router, rtr_state_obj: api_rtrstate.RouterState, interconnect_allocations: dict):
        """Generate SRL configuration for RouterInterconnect.

        This generates the complete network instance configuration using the same logic as routerdeployment,
        including protocols, BGP, router leaking, and IP load balancing.

        Args:
            cr_obj: RouterInterconnect CR object
            node_cr: Node CR dict
            rtr_cr_obj: Router CR object (from target namespace)
            rtr_state_obj: RouterState CR object (from target namespace)
            interconnect_allocations: Allocations for interconnect-specific resources
        """
        node_name = node_cr[Y_METADATA][Y_NAME]
        configs = []

        # Build the complete network instance configuration
        router_id = EdaUtils.get_router_id(rtr_cr_obj=rtr_cr_obj, node_name=node_name)
        # Get primary/Base network instance name from RouterState
        configured_name = EdaUtils.get_router_configured_name(rtr_cr_obj=rtr_cr_obj)
        router_allocations = {
            'evi': rtr_state_obj.spec.evi,
            'vni': rtr_state_obj.spec.vni,
            'tunnelIndex': rtr_state_obj.spec.tunnel_index,
            'importTarget': rtr_state_obj.spec.import_target,
            'exportTarget': rtr_state_obj.spec.export_target,
        }
        # Get the correct version-specific handler from routerdeployment
        router_deploy_handler = rtr_deploy_handlers.get_config_handler(node_cr)
        if not router_deploy_handler:
            raise Exception(f"No config handler found for node {node_name}")

        dci_info = DCIInfo()
        if cr_obj.spec.primary_bgp_instance is not None and cr_obj.spec.primary_bgp_instance.domain_id is not None:
            dci_info.domain_id = cr_obj.spec.primary_bgp_instance.domain_id

        router_deploy_handler.add_router_configs(rtr_cr_obj=rtr_cr_obj,
                                                 node_name=node_name,
                                                 allocations=router_allocations,
                                                 configs=configs,
                                                 dci_info=dci_info)

        # Generate BGP instance config for interconnect
        self._add_interconnect_config(intc_cr_obj=cr_obj,
                                      rtr_cr_obj=rtr_cr_obj,
                                      rtr_state_obj=rtr_state_obj,
                                      interconnect_allocations=interconnect_allocations,
                                      configs=configs,
                                      router_id=router_id,
                                      configured_name=configured_name
                                      )

        # Create Config CR
        eda.update_cr(
            schema=s.CONFIG_SCHEMA,
            name=f'rtrinterconnect-{cr_obj.metadata.name}-{node_name}',
            spec={'node-endpoint': node_name, 'configs': configs}
        )

    # Add interconnect configuration
    def _add_interconnect_config(self,
                                 intc_cr_obj: api_rtrintc.RouterInterconnect,
                                 rtr_cr_obj: api_rtr.Router,
                                 rtr_state_obj: api_rtrstate.RouterState,
                                 interconnect_allocations: dict,
                                 router_id: str,
                                 configs: list,
                                 configured_name: str):
        # get router config from configs list
        path = f'.network-instance{{.name=="{configured_name}"}}'
        path_config = None
        for cfg in configs:
            if cfg['path'] == path:
                path_config = cfg
                break
        if not path_config:
            raise Exception(f"Network instance configuration not found for router {configured_name}")
        rtr_ni_config = json.loads(path_config['config']) if path_config else {}
        control_plane = intc_cr_obj.spec.interconnect_bgp_instance.control_plane
        configs += SrlUtils.get_mpls_service_dynamic_label_block_config()
        if control_plane == api_rtrintc.ENUM_ROUTERINTERCONNECTBGPSERVICEINSTANCE_CONTROL_PLANE_IPVPN:
            self._add_ipvpn_control_plane_config(intc_cr_obj=intc_cr_obj, allocations=interconnect_allocations, rtr_ni_config=rtr_ni_config)
            self._add_bgp_instance_config(intc_cr_obj=intc_cr_obj, router_id=router_id, rtr_cr_obj=rtr_cr_obj, rtr_ni_config=rtr_ni_config)
        elif control_plane == api_rtrintc.ENUM_ROUTERINTERCONNECTBGPSERVICEINSTANCE_CONTROL_PLANE_EVPN:
            self._add_evpn_control_plane_config(intc_cr_obj=intc_cr_obj, allocations=interconnect_allocations, rtr_ni_config=rtr_ni_config, configs=configs)
            self._add_bgp_instance_config(intc_cr_obj=intc_cr_obj, router_id=router_id, rtr_cr_obj=rtr_cr_obj, rtr_ni_config=rtr_ni_config)

        path_config['config'] = json.dumps(rtr_ni_config)

    def _add_mpls_encap_config(self, intc_cr_obj: api_rtrintc.RouterInterconnect, instance_config: dict):
        instance_config['encapsulation-type'] = 'mpls'
        if intc_cr_obj.spec.interconnect_bgp_instance.mpls is not None and intc_cr_obj.spec.interconnect_bgp_instance.mpls.allowed_tunnel_types is not None and len(intc_cr_obj.spec.interconnect_bgp_instance.mpls.allowed_tunnel_types) > 0:
            mpls_cfg = instance_config.setdefault('mpls', {})
            mpls_cfg['next-hop-resolution'] = {
                'allowed-tunnel-types': [SrlUtils.get_tunnel_type_name(tunnel_type) for tunnel_type in intc_cr_obj.spec.interconnect_bgp_instance.mpls.allowed_tunnel_types]
            }

    def _add_vxlan_encap_config(self, intc_cr_obj: api_rtrintc.RouterInterconnect, allocations: dict, instance_config: dict, rtr_ni_config: dict, configs: list):
        tunnel_index = allocations[api_rtrstate.constants.Y_TUNNELINDEX]
        tunnel_interface = f'vxlan{DEFAULT_VXLAN_IF_INDEX}.{tunnel_index}'
        instance_config['vxlan-interface'] = tunnel_interface
        rtr_ni_config.setdefault('vxlan-interface', []).append({'name': tunnel_interface})
        vni = allocations[api_rtrstate.constants.Y_VNI]
        configs.append(SrlUtils.get_vxlan_if_config(tunnel_index=tunnel_index, vni=vni, type='routed'))

    def _add_bgp_instance_config(self, intc_cr_obj: api_rtrintc.RouterInterconnect, router_id: str, rtr_cr_obj: api_rtr.Router, rtr_ni_config: dict):
        bgp_inst_cfg = {
            'id': BGP_INSTANCE_ID_2,
        }
        if intc_cr_obj.spec.interconnect_bgp_instance.route_distinguisher is not None and intc_cr_obj.spec.interconnect_bgp_instance.route_distinguisher.type is not None:
            alloc_key = EdaUtils.get_interconnect_allocation_key(prefix="rtrintc",
                                                                 name=rtr_cr_obj.metadata.name,
                                                                 namespace=rtr_cr_obj.metadata.namespace)
            bgp_inst_cfg['route-distinguisher'] = {
                'rd': EdaUtils.get_rd_with_type(router_id=router_id,
                                                asn=rtr_cr_obj.spec.bgp.autonomous_system,
                                                rd_type=intc_cr_obj.spec.interconnect_bgp_instance.route_distinguisher.type,
                                                assigned_number=intc_cr_obj.spec.interconnect_bgp_instance.route_distinguisher.assigned_number,
                                                rd_pool=intc_cr_obj.spec.interconnect_bgp_instance.route_distinguisher.rd_pool,
                                                alloc_key=alloc_key)
            }

        if intc_cr_obj.spec.interconnect_bgp_instance.import_target is not None:
            route_target_cfg = bgp_inst_cfg.setdefault('route-target', {})
            route_target_cfg['import-rt'] = intc_cr_obj.spec.interconnect_bgp_instance.import_target
        if intc_cr_obj.spec.interconnect_bgp_instance.export_target is not None:
            route_target_cfg = bgp_inst_cfg.setdefault('route-target', {})
            route_target_cfg['export-rt'] = intc_cr_obj.spec.interconnect_bgp_instance.export_target
        if intc_cr_obj.spec.interconnect_bgp_instance.import_policy is not None:
            bgp_inst_cfg['import-policy'] = [intc_cr_obj.spec.interconnect_bgp_instance.import_policy]
        if intc_cr_obj.spec.interconnect_bgp_instance.export_policy is not None:
            bgp_inst_cfg['export-policy'] = [intc_cr_obj.spec.interconnect_bgp_instance.export_policy]

        protocols_cfg = rtr_ni_config.setdefault('protocols', {})
        bgp_vpn_cfg = protocols_cfg.setdefault('bgp-vpn', {})
        if intc_cr_obj.spec.interconnect_bgp_instance.control_plane == api_rtrintc.ENUM_ROUTERINTERCONNECTBGPSERVICEINSTANCE_CONTROL_PLANE_EVPN:
            if rtr_cr_obj.spec.type == api_rtr.ENUM_ROUTERSPEC_TYPE_EVPNVXLAN or rtr_cr_obj.spec.type == api_rtr.ENUM_ROUTERSPEC_TYPE_EVPNMPLS:
                bgp_vpn_cfg['allow-export'] = {}
        bgp_vpn_instances = bgp_vpn_cfg.setdefault('bgp-instance', [])
        bgp_vpn_instances.append(bgp_inst_cfg)

    def _add_ipvpn_control_plane_config(self, intc_cr_obj: api_rtrintc.RouterInterconnect, allocations: dict, rtr_ni_config: dict):
        bgp_ipvpn_inst_cfg = {
            'id': BGP_INSTANCE_ID_2,
            'ecmp': DEFAULT_ECMP,
        }
        if intc_cr_obj.spec.interconnect_bgp_instance.domain_id is not None:
            bgp_ipvpn_inst_cfg['dpath-domain-id'] = intc_cr_obj.spec.interconnect_bgp_instance.domain_id

        # Add encapsulation configuration
        if intc_cr_obj.spec.interconnect_bgp_instance.encapsulation == api_rtrintc.ENUM_ROUTERINTERCONNECTBGPSERVICEINSTANCE_ENCAPSULATION_MPLS:
            self._add_mpls_encap_config(intc_cr_obj=intc_cr_obj, instance_config=bgp_ipvpn_inst_cfg)

        protocols_cfg = rtr_ni_config.setdefault('protocols', {})
        bgp_ipvpn_cfg = protocols_cfg.setdefault('bgp-ipvpn', {})
        bgp_ipvpn_instances = bgp_ipvpn_cfg.setdefault('bgp-instance', [])
        bgp_ipvpn_instances.append(bgp_ipvpn_inst_cfg)

    def _add_evpn_control_plane_config(self, intc_cr_obj: api_rtrintc.RouterInterconnect, allocations: dict, rtr_ni_config: dict, configs: list):
        if intc_cr_obj.spec.interconnect_bgp_instance.evi is None:
            raise e.InvalidInput("EVI is required in EVPN control plane on SRLinux")

        bgp_evpn_instance_cfg = {
            'id': BGP_INSTANCE_ID_2,
            'evi': intc_cr_obj.spec.interconnect_bgp_instance.evi,
            'ecmp': DEFAULT_ECMP,
            'multi-homing-mode': 'network',
        }
        if intc_cr_obj.spec.interconnect_bgp_instance.domain_id is not None:
            bgp_evpn_instance_cfg['dpath-domain-id'] = intc_cr_obj.spec.interconnect_bgp_instance.domain_id

        # Add encapsulation configuration
        if intc_cr_obj.spec.interconnect_bgp_instance.encapsulation == api_rtrintc.ENUM_ROUTERINTERCONNECTBGPSERVICEINSTANCE_ENCAPSULATION_MPLS:
            self._add_mpls_encap_config(intc_cr_obj=intc_cr_obj, instance_config=bgp_evpn_instance_cfg)
        elif intc_cr_obj.spec.interconnect_bgp_instance.encapsulation == api_rtrintc.ENUM_ROUTERINTERCONNECTBGPSERVICEINSTANCE_ENCAPSULATION_VXLAN:
            bgp_evpn_instance_cfg['routes'] = {
                'route-table': {
                    'mac-ip': {
                        'advertise-gateway-mac': True
                    }
                }
            }
            self._add_vxlan_encap_config(intc_cr_obj=intc_cr_obj, allocations=allocations, instance_config=bgp_evpn_instance_cfg, rtr_ni_config=rtr_ni_config, configs=configs)

        protocols_cfg = rtr_ni_config.setdefault('protocols', {})
        bgp_evpn_cfg = protocols_cfg.setdefault('bgp-evpn', {})
        bgp_evpn_instances = bgp_evpn_cfg.setdefault('bgp-instance', [])
        bgp_evpn_instances.append(bgp_evpn_instance_cfg)
