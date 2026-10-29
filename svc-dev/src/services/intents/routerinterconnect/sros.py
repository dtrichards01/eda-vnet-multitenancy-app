#!/usr/bin/env python3
import json

import eda_common as eda
import utils.schema as s
from common.metadata import Y_METADATA, Y_NAME
from services.intents.common.utils import (
    SrosUtils,
    EdaUtils,
    DEFAULT_ECMP,
    BGP_INSTANCE_ID_1,
    BGP_INSTANCE_ID_2,
)
from services.intents.routerdeployment import handlers as rtr_deploy_handlers

from services.intents.common.imports import (
    routerinterconnect as api_rtrintc,
    router as api_rtr,
    routerstate as api_rtrstate,
)


class SrosBaseConfigHandler:
    def handle_cr(self, cr_obj: api_rtrintc.RouterInterconnect, node_cr,
                  rtr_cr_obj: api_rtr.Router,
                  rtr_state_obj: api_rtrstate.RouterState,
                  interconnect_allocations: dict):
        """Generate SROS configuration for RouterInterconnect.

        This generates the complete VPRN configuration using the same logic as
        routerdeployment, including protocols, BGP, and router leaking.

        Args:
            cr_obj: RouterInterconnect CR object
            node_cr: Node CR dict
            rtr_cr_obj: Router CR object (from target namespace)
            rtr_state_obj: RouterState CR object (from target namespace)
            interconnect_allocations: Allocations for interconnect-specific resources
        """
        node_name = node_cr[Y_METADATA][Y_NAME]
        configs = []

        router_id = EdaUtils.get_router_id(rtr_cr_obj=rtr_cr_obj, node_name=node_name)
        configured_name = EdaUtils.get_router_configured_name(rtr_cr_obj=rtr_cr_obj)
        router_allocations = {
            'evi': rtr_state_obj.spec.evi,
            'vni': rtr_state_obj.spec.vni,
            'tunnelIndex': rtr_state_obj.spec.tunnel_index,
            'importTarget': rtr_state_obj.spec.import_target,
            'exportTarget': rtr_state_obj.spec.export_target,
        }

        router_deploy_handler = rtr_deploy_handlers.get_config_handler(node_cr)
        if not router_deploy_handler:
            raise Exception(f"No config handler found for node {node_name}")

        vprn_config = router_deploy_handler.get_vprn_config(
            rtr_cr_obj=rtr_cr_obj, node_name=node_name,
        )

        base_domain_id = None
        primary = cr_obj.spec.primary_bgp_instance
        if primary is not None and primary.domain_id is not None:
            base_domain_id = primary.domain_id

        self._add_base_instance(
            cr_obj=cr_obj,
            rtr_cr_obj=rtr_cr_obj,
            router_deploy_handler=router_deploy_handler,
            router_allocations=router_allocations,
            router_id=router_id,
            configured_name=configured_name,
            vprn_config=vprn_config,
            configs=configs,
            base_domain_id=base_domain_id,
        )

        self._add_interconnect_config(
            intc_cr_obj=cr_obj,
            rtr_cr_obj=rtr_cr_obj,
            interconnect_allocations=interconnect_allocations,
            router_id=router_id,
            vprn_config=vprn_config,
        )

        configs.append({
            "path": f'.configure.service.vprn{{.service-name=="{configured_name}"}}',
            "config": json.dumps(vprn_config),
            "operation": "Create",
        })

        eda.update_cr(
            schema=s.CONFIG_SCHEMA,
            name=f'rtrinterconnect-{cr_obj.metadata.name}-{node_name}',
            spec={'node-endpoint': node_name, 'configs': configs},
        )

    def _add_base_instance(self, cr_obj: api_rtrintc.RouterInterconnect,
                           rtr_cr_obj: api_rtr.Router,
                           router_deploy_handler,
                           router_allocations: dict, router_id: str,
                           configured_name: str, vprn_config: dict,
                           configs: list, base_domain_id: str | None):
        """Dispatch base-instance configuration based on router type and encapsulation."""
        rtr_type = rtr_cr_obj.spec.type
        intc_encap = cr_obj.spec.interconnect_bgp_instance.encapsulation

        if (rtr_type == api_rtr.ENUM_ROUTERSPEC_TYPE_EVPNVXLAN
                and intc_encap == api_rtrintc.ENUM_ROUTERINTERCONNECTBGPSERVICEINSTANCE_ENCAPSULATION_VXLAN):
            router_deploy_handler.add_bvpls_config(
                rtr_cr_obj=rtr_cr_obj, configs=configs, allocations=router_allocations,
            )
            router_deploy_handler.add_backhaul_service_config(
                router_name=configured_name, vprn_cfg=vprn_config,
            )
        elif rtr_type == api_rtr.ENUM_ROUTERSPEC_TYPE_IPVPN:
            router_deploy_handler.add_ipvpn_config(
                rtr_cr_obj=rtr_cr_obj,
                allocations=router_allocations,
                router_id=router_id,
                vprn_cfg=vprn_config,
                domain_id=base_domain_id,
            )
        else:
            self._add_base_evpn_instance(
                rtr_cr_obj=rtr_cr_obj,
                allocations=router_allocations,
                vprn_config=vprn_config,
                domain_id=base_domain_id,
            )

    def _add_interconnect_config(self, intc_cr_obj: api_rtrintc.RouterInterconnect,
                                 rtr_cr_obj: api_rtr.Router,
                                 interconnect_allocations: dict,
                                 router_id: str, vprn_config: dict):
        control_plane = intc_cr_obj.spec.interconnect_bgp_instance.control_plane
        if control_plane == api_rtrintc.ENUM_ROUTERINTERCONNECTBGPSERVICEINSTANCE_CONTROL_PLANE_IPVPN:
            self._add_ipvpn_control_plane_config(
                intc_cr_obj=intc_cr_obj,
                rtr_cr_obj=rtr_cr_obj,
                router_id=router_id,
                vprn_config=vprn_config,
            )
        elif control_plane == api_rtrintc.ENUM_ROUTERINTERCONNECTBGPSERVICEINSTANCE_CONTROL_PLANE_EVPN:
            self._add_evpn_control_plane_config(
                rtr_cr_obj=rtr_cr_obj,
                intc_cr_obj=intc_cr_obj,
                interconnect_allocations=interconnect_allocations,
                router_id=router_id,
                vprn_config=vprn_config,
            )

    def _add_mpls_tunnel_config(self, allowed_tunnel_types: list[str] | None,
                                mpls_cfg: dict):
        resolution_filter = {}
        for tunnel_type in allowed_tunnel_types or []:
            resolution_filter[SrosUtils.get_tunnel_type_name(tunnel_type)] = True
        mpls_cfg['auto-bind-tunnel'] = {
            'ecmp': DEFAULT_ECMP,
            'resolution': 'filter',
            'resolution-filter': resolution_filter,
        }

    def _get_route_distinguisher(self, intc_cr_obj: api_rtrintc.RouterInterconnect,
                                 rtr_cr_obj: api_rtr.Router,
                                 router_id: str) -> str:
        rd_spec = intc_cr_obj.spec.interconnect_bgp_instance.route_distinguisher
        if rd_spec is None or rd_spec.type is None:
            return 'auto-rd'

        router_ref = intc_cr_obj.spec.router_ref
        alloc_key = EdaUtils.get_interconnect_allocation_key(
            prefix="rtrintc",
            name=router_ref.name,
            namespace=router_ref.namespace or intc_cr_obj.metadata.namespace,
        )
        bgp = rtr_cr_obj.spec.bgp
        return EdaUtils.get_rd_with_type(
            router_id=router_id,
            asn=bgp.autonomous_system if bgp is not None else None,
            rd_type=rd_spec.type,
            assigned_number=rd_spec.assigned_number,
            rd_pool=rd_spec.rd_pool,
            alloc_key=alloc_key,
        )

    def _apply_vrf_targets_and_policies(self, cfg: dict,
                                        import_target: str | None = None,
                                        export_target: str | None = None,
                                        import_policy: str | None = None,
                                        export_policy: str | None = None):
        """Apply VRF target and import/export policy settings to a config dict."""
        rt_config = {}
        if import_target:
            rt_config['import-community'] = import_target
        if export_target:
            rt_config['export-community'] = export_target
        if rt_config:
            cfg['vrf-target'] = rt_config
        if import_policy:
            cfg['vrf-import'] = {'policy': [import_policy]}
        if export_policy:
            cfg['vrf-export'] = {'policy': [export_policy]}

    def _add_ipvpn_control_plane_config(self, intc_cr_obj: api_rtrintc.RouterInterconnect,
                                        rtr_cr_obj: api_rtr.Router,
                                        router_id: str, vprn_config: dict):
        intc_bgp = intc_cr_obj.spec.interconnect_bgp_instance
        route_distinguisher = self._get_route_distinguisher(
            intc_cr_obj=intc_cr_obj, rtr_cr_obj=rtr_cr_obj, router_id=router_id,
        )
        mpls_instance_cfg = {
            'admin-state': 'enable',
            'route-distinguisher': route_distinguisher,
        }
        if intc_bgp.domain_id:
            mpls_instance_cfg['domain-id'] = intc_bgp.domain_id
        if intc_bgp.mpls is not None and intc_bgp.mpls.allowed_tunnel_types is not None:
            self._add_mpls_tunnel_config(
                allowed_tunnel_types=intc_bgp.mpls.allowed_tunnel_types,
                mpls_cfg=mpls_instance_cfg,
            )
        self._apply_vrf_targets_and_policies(
            mpls_instance_cfg,
            import_target=intc_bgp.import_target,
            export_target=intc_bgp.export_target,
            import_policy=intc_bgp.import_policy,
            export_policy=intc_bgp.export_policy,
        )
        vprn_config['bgp-ipvpn'] = {'mpls': mpls_instance_cfg}

    def _add_base_evpn_instance(self, rtr_cr_obj: api_rtr.Router,
                                allocations: dict, vprn_config: dict,
                                domain_id: str | None = None):
        rtr_type = rtr_cr_obj.spec.type
        if rtr_type == api_rtr.ENUM_ROUTERSPEC_TYPE_EVPNVXLAN:
            self._add_evpn_vxlan_instance(
                vprn_config=vprn_config,
                domain_id=domain_id,
                allocations=allocations,
            )
        elif rtr_type == api_rtr.ENUM_ROUTERSPEC_TYPE_EVPNMPLS:
            self._add_evpn_mpls_instance(
                vprn_config=vprn_config,
                domain_id=domain_id,
                allocations=allocations,
                instance_idx=BGP_INSTANCE_ID_1,
                allowed_tunnel_types=rtr_cr_obj.spec.encap_options.mpls.allowed_tunnel_types,
            )

    def _add_evpn_control_plane_config(self, rtr_cr_obj: api_rtr.Router,
                                       intc_cr_obj: api_rtrintc.RouterInterconnect,
                                       interconnect_allocations: dict,
                                       router_id: str, vprn_config: dict):
        rtr_type = rtr_cr_obj.spec.type
        skip_evi = True

        if rtr_type in (api_rtr.ENUM_ROUTERSPEC_TYPE_EVPNVXLAN,
                        api_rtr.ENUM_ROUTERSPEC_TYPE_EVPNMPLS):
            vprn_config['allow-export-bgp-vpn'] = True
        elif rtr_type == api_rtr.ENUM_ROUTERSPEC_TYPE_IPVPN:
            skip_evi = False

        intc_bgp = intc_cr_obj.spec.interconnect_bgp_instance
        route_distinguisher = self._get_route_distinguisher(
            intc_cr_obj=intc_cr_obj, rtr_cr_obj=rtr_cr_obj, router_id=router_id,
        )
        encap = intc_bgp.encapsulation

        if encap == api_rtrintc.ENUM_ROUTERINTERCONNECTBGPSERVICEINSTANCE_ENCAPSULATION_VXLAN:
            self._add_evpn_vxlan_instance(
                vprn_config=vprn_config,
                domain_id=intc_bgp.domain_id,
                allocations=interconnect_allocations,
                import_policy=intc_bgp.import_policy,
                export_policy=intc_bgp.export_policy,
                route_distinguisher=route_distinguisher,
                skip_evi=skip_evi,
            )
        elif encap == api_rtrintc.ENUM_ROUTERINTERCONNECTBGPSERVICEINSTANCE_ENCAPSULATION_MPLS:
            instance_idx = (
                BGP_INSTANCE_ID_2
                if rtr_type == api_rtr.ENUM_ROUTERSPEC_TYPE_EVPNMPLS
                else BGP_INSTANCE_ID_1
            )
            self._add_evpn_mpls_instance(
                vprn_config=vprn_config,
                domain_id=intc_bgp.domain_id,
                allocations=interconnect_allocations,
                instance_idx=instance_idx,
                route_distinguisher=route_distinguisher,
                allowed_tunnel_types=intc_bgp.mpls.allowed_tunnel_types,
                import_policy=intc_bgp.import_policy,
                export_policy=intc_bgp.export_policy,
                skip_evi=skip_evi,
            )

    def _add_evpn_vxlan_instance(self, vprn_config: dict,
                                 domain_id: str | None, allocations: dict,
                                 import_policy: str | None = None,
                                 export_policy: str | None = None,
                                 route_distinguisher: str = 'auto-rd',
                                 skip_evi: bool = False):
        vprn_config['vxlan'] = {
            'instance': [{
                'vxlan-instance': BGP_INSTANCE_ID_1,
                'vni': allocations['vni'],
            }],
        }
        evpn_inst_cfg = {
            'bgp-instance': BGP_INSTANCE_ID_1,
            'admin-state': 'enable',
            'route-distinguisher': route_distinguisher,
            'vxlan-instance': BGP_INSTANCE_ID_1,
        }
        if not skip_evi:
            evpn_inst_cfg['evi'] = allocations['evi']
        self._apply_vrf_targets_and_policies(
            evpn_inst_cfg,
            import_target=allocations.get('importTarget'),
            export_target=allocations.get('exportTarget'),
            import_policy=import_policy,
            export_policy=export_policy,
        )
        if domain_id is not None:
            evpn_inst_cfg['domain-id'] = domain_id

        evpn_cfg = vprn_config.setdefault('bgp-evpn', {})
        evpn_cfg.setdefault('vxlan', []).append(evpn_inst_cfg)

    def _add_evpn_mpls_instance(self, vprn_config: dict,
                                domain_id: str | None, allocations: dict,
                                instance_idx: int,
                                allowed_tunnel_types: list[str] | None,
                                route_distinguisher: str = 'auto-rd',
                                import_policy: str | None = None,
                                export_policy: str | None = None,
                                skip_evi: bool = False):
        evpn_inst_cfg = {
            'bgp-instance': instance_idx,
            'admin-state': 'enable',
            'route-distinguisher': route_distinguisher,
        }
        if not skip_evi:
            evpn_inst_cfg['evi'] = allocations['evi']
        self._apply_vrf_targets_and_policies(
            evpn_inst_cfg,
            import_target=allocations.get('importTarget'),
            export_target=allocations.get('exportTarget'),
            import_policy=import_policy,
            export_policy=export_policy,
        )
        self._add_mpls_tunnel_config(
            allowed_tunnel_types=allowed_tunnel_types, mpls_cfg=evpn_inst_cfg,
        )
        if domain_id is not None:
            evpn_inst_cfg['domain-id'] = domain_id

        evpn_cfg = vprn_config.setdefault('bgp-evpn', {})
        evpn_cfg.setdefault('mpls', []).append(evpn_inst_cfg)
