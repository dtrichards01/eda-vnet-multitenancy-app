#!/usr/bin/env python3
import eda_common as eda
import eda_config as ecfg
import utils.exceptions as e
from utils.schema import CONFIG_SCHEMA
import json
from services.intents.common.utils import (
    EdaUtils,
    SrosUtils,
    BGP_INSTANCE_ID_1,
)
from utils.log import log_msg
from routing.intents.common.utils import is_only_spaces
import routingpolicies.intents.common.policycommon as pcomm
from services.intents.common.imports import (
    router as api_router,
    routerdeployment as api_routerdepl,
    keychain as api_keychain,
    Y_METADATA,
    Y_NAME,
)

ANNOTATION_SROS_EVPN_IFF = 'routers.services.eda.nokia.com/sros-evpn-iff'


class SrosBaseConfigHandler:
    def handle_cr(self, cr_obj: api_routerdepl.RouterDeployment, node_cr, rtr_cr_obj: api_router.Router, allocations: dict):
        node_name = node_cr[Y_METADATA][Y_NAME]
        configs = []
        self.add_router_configs(rtr_cr_obj=rtr_cr_obj, node_name=node_name, allocations=allocations, configs=configs)

        eda.update_cr(schema=CONFIG_SCHEMA,
                      name=f'rtrcfg-{rtr_cr_obj.metadata.name}-{node_name}',
                      spec={'node-endpoint': node_name, 'configs': configs})

    def _should_use_iff_mode(self, rtr_cr_obj: api_router.Router) -> bool:
        """Returns True if legacy IFF unnumbered mode should be used.

        Checks for annotation 'routers.services.eda.nokia.com/sros-evpn-iff'.
        Only the value 'true' (case-insensitive) triggers IFF mode.
        Any other value or missing annotation uses IFL mode (default).
        """
        if rtr_cr_obj.metadata.annotations is None:
            return False
        annotation_value = rtr_cr_obj.metadata.annotations.get(ANNOTATION_SROS_EVPN_IFF, 'false')
        return annotation_value.lower() == 'true'

    def add_router_configs(self, rtr_cr_obj: api_router.Router, node_name: str, allocations: dict, configs: list):
        # Only create SBD VPLS if using IFF mode (annotation present) for EVPN routers
        if rtr_cr_obj.spec.type != api_router.ENUM_ROUTERSPEC_TYPE_SIMPLE:
            if self._should_use_iff_mode(rtr_cr_obj):
                self.add_bvpls_config(rtr_cr_obj=rtr_cr_obj, configs=configs, allocations=allocations)

        self._add_vprn_config(rtr_cr_obj=rtr_cr_obj, configs=configs, node_name=node_name, allocations=allocations)

        self._add_ip_alias_cfg(rtr_cr_obj=rtr_cr_obj, node_name=node_name, configs=configs, allocations=allocations)

    def add_bvpls_config(self, rtr_cr_obj: api_router.Router, configs, allocations: dict):
        if rtr_cr_obj.spec.type == api_router.ENUM_ROUTERSPEC_TYPE_IPVPN:
            return
        rtr_configured_name = EdaUtils.get_router_configured_name(rtr_cr_obj=rtr_cr_obj)
        svc_name = f'sbd-{rtr_configured_name}'

        config = {
            'admin-state': 'enable',
            'description': svc_name,
            'customer': 'eda',
            'routed-vpls': {},
        }
        self._add_evpn_vxlan_cfg(rtr_cr_obj=rtr_cr_obj, config=config, allocations=allocations)
        self._add_evpn_mpls_cfg(rtr_cr_obj=rtr_cr_obj, config=config, allocations=allocations)

        log_msg(f'bvpls config : {svc_name} : \n {json.dumps(config)}')
        configs.append({
            "path": f'.configure.service.vpls{{.service-name=="{svc_name}"}}',
            "config": json.dumps(config),
            "operation": "Create"
        })

    def _add_evpn_vxlan_cfg(self, rtr_cr_obj: api_router.Router, config: dict, allocations: dict):
        if rtr_cr_obj.spec.type != api_router.ENUM_ROUTERSPEC_TYPE_EVPNVXLAN:
            return
        vni = allocations['vni']
        evi = allocations['evi']
        import_target = allocations['importTarget']
        export_target = allocations['exportTarget']

        config['bgp'] = [{
            'bgp-instance': BGP_INSTANCE_ID_1,
            'route-distinguisher': 'auto-rd',
            'route-target': {
                'export': export_target,
                'import': import_target
            }
        }]
        config['vxlan'] = {
            'instance': [
                {
                    'vxlan-instance': 1,
                    'vni': vni
                }
            ]
        }

        config['bgp-evpn'] = {
            'evi': evi,
            'routes': {
                'mac-ip': {
                    'advertise': True
                },
                'ip-prefix': {
                    'advertise': True,
                    'include-direct-interface-host': True
                }
            },
            'vxlan': [
                {
                    'bgp-instance': BGP_INSTANCE_ID_1,
                    'admin-state': 'enable',
                    'vxlan-instance': 1,
                    'ecmp': 8
                }
            ]
        }

    def _add_evpn_mpls_cfg(self, rtr_cr_obj: api_router.Router, config, allocations: dict):
        if rtr_cr_obj.spec.type != api_router.ENUM_ROUTERSPEC_TYPE_EVPNMPLS:
            return
        evi = allocations['evi']
        import_target = allocations['importTarget']
        export_target = allocations['exportTarget']

        config['bgp'] = [{
            'bgp-instance': BGP_INSTANCE_ID_1,
            'route-distinguisher': 'auto-rd',
            'route-target': {
                'export': export_target,
                'import': import_target
            }
        }]

        mpls_cfg = {
            'bgp-instance': BGP_INSTANCE_ID_1,
            'admin-state': 'enable',
            'ecmp': 8,
        }
        if rtr_cr_obj.spec.encap_options is not None and rtr_cr_obj.spec.encap_options.mpls is not None:
            if rtr_cr_obj.spec.encap_options.mpls.allowed_tunnel_types is not None and len(rtr_cr_obj.spec.encap_options.mpls.allowed_tunnel_types) > 0:
                resolution_filter = {}
                for tunnel_type in rtr_cr_obj.spec.encap_options.mpls.allowed_tunnel_types:
                    resolution_filter[SrosUtils.get_tunnel_type_name(tunnel_type)] = True
                mpls_cfg['auto-bind-tunnel'] = {
                    'resolution': 'filter',
                    'resolution-filter': resolution_filter
                }

        config['bgp-evpn'] = {
            'evi': evi,
            'routes': {
                'mac-ip': {
                    'advertise': True
                },
                'ip-prefix': {
                    'advertise': True,
                    'include-direct-interface-host': True
                }
            },
            'mpls': [mpls_cfg]
        }

    def add_ipvpn_config(self, rtr_cr_obj: api_router.Router, allocations: dict, router_id: str, vprn_cfg: dict, domain_id: str = None):
        # we need evi for RD
        evi = allocations['evi']
        import_target = allocations['importTarget']
        export_target = allocations['exportTarget']
        mpls_cfg = {
            'admin-state': 'enable',
            'route-distinguisher': EdaUtils.get_rd(router_id=router_id, evi=evi),
            'vrf-target': {
                'export-community': export_target,
                'import-community': import_target
            }
        }

        if domain_id is not None:
            mpls_cfg['domain-id'] = domain_id
        if rtr_cr_obj.spec.encap_options is not None and rtr_cr_obj.spec.encap_options.mpls is not None:
            if rtr_cr_obj.spec.encap_options.mpls.allowed_tunnel_types is not None and len(rtr_cr_obj.spec.encap_options.mpls.allowed_tunnel_types) > 0:
                resolution_filter = {}
                for tunnel_type in rtr_cr_obj.spec.encap_options.mpls.allowed_tunnel_types:
                    resolution_filter[SrosUtils.get_tunnel_type_name(tunnel_type)] = True
                mpls_cfg['auto-bind-tunnel'] = {
                    'resolution': 'filter',
                    'resolution-filter': resolution_filter
                }
        ipvpn_cfg = {
            'mpls': mpls_cfg
        }
        vprn_cfg['bgp-ipvpn'] = ipvpn_cfg

    def _add_evpn_vxlan_cfg_ifl(self, rtr_cr_obj: api_router.Router, vprn_cfg: dict, allocations: dict):
        """Add IFL mode EVPN VXLAN config directly to VPRN (no SBD VPLS)."""
        vni = allocations['vni']
        evi = allocations['evi']
        import_target = allocations['importTarget']
        export_target = allocations['exportTarget']

        vprn_cfg['vxlan'] = {
            'instance': [
                {
                    'vxlan-instance': 1,
                    'vni': vni
                }
            ]
        }

        vprn_cfg['bgp-evpn'] = {
            'vxlan': [
                {
                    'bgp-instance': BGP_INSTANCE_ID_1,
                    'admin-state': 'enable',
                    'route-distinguisher': 'auto-rd',
                    'evi': evi,
                    'vxlan-instance': 1,
                    'vrf-target': {
                        'import-community': import_target,
                        'export-community': export_target
                    }
                }
            ]
        }

    def _add_evpn_mpls_cfg_ifl(self, rtr_cr_obj: api_router.Router, vprn_cfg: dict, allocations: dict):
        """Add IFL mode EVPN MPLS config directly to VPRN (no SBD VPLS)."""
        evi = allocations['evi']
        import_target = allocations['importTarget']
        export_target = allocations['exportTarget']

        mpls_cfg = {
            'bgp-instance': BGP_INSTANCE_ID_1,
            'admin-state': 'enable',
            'route-distinguisher': 'auto-rd',
            'evi': evi,
            'vrf-target': {
                'import-community': import_target,
                'export-community': export_target
            }
        }

        if rtr_cr_obj.spec.encap_options is not None and rtr_cr_obj.spec.encap_options.mpls is not None:
            if rtr_cr_obj.spec.encap_options.mpls.allowed_tunnel_types is not None and len(rtr_cr_obj.spec.encap_options.mpls.allowed_tunnel_types) > 0:
                resolution_filter = {}
                for tunnel_type in rtr_cr_obj.spec.encap_options.mpls.allowed_tunnel_types:
                    resolution_filter[SrosUtils.get_tunnel_type_name(tunnel_type)] = True
                mpls_cfg['auto-bind-tunnel'] = {
                    'resolution': 'filter',
                    'resolution-filter': resolution_filter
                }

        vprn_cfg['bgp-evpn'] = {
            'mpls': [mpls_cfg]
        }

    def add_backhaul_service_config(self, router_name: str, vprn_cfg: dict):
        svc_name = f'sbd-{router_name}'
        intf_cfg = {
            'interface-name': f'to-{svc_name}',
            'vpls': [
                {
                    'vpls-name': svc_name,
                    'evpn-tunnel': {
                        'ipv6-gateway-address': 'mac'
                    }
                }
            ],
            'ipv6': {}
        }
        vprn_cfg.setdefault('interface', []).append(intf_cfg)

    def get_vprn_config(self, rtr_cr_obj: api_router.Router, node_name: str):
        router_id = EdaUtils.get_router_id(rtr_cr_obj=rtr_cr_obj, node_name=node_name)
        desc = rtr_cr_obj.spec.description if rtr_cr_obj.spec.description is not None else rtr_cr_obj.metadata.name
        ecmp_val = rtr_cr_obj.spec.ecmp if rtr_cr_obj.spec.ecmp is not None else 8
        return {
            'admin-state': 'enable',
            'description': desc,
            'customer': 'eda',
            'ecmp': ecmp_val,
            'router-id': router_id,
        }

    def _add_vprn_config(self, rtr_cr_obj: api_router.Router, configs: list, node_name: str, allocations: dict):
        rtr_configured_name = EdaUtils.get_router_configured_name(rtr_cr_obj=rtr_cr_obj)
        router_id = EdaUtils.get_router_id(rtr_cr_obj=rtr_cr_obj, node_name=node_name)
        vprn_cfg = self.get_vprn_config(rtr_cr_obj=rtr_cr_obj, node_name=node_name)

        self._add_ip_load_balancing(rtr_cr_obj=rtr_cr_obj, node_name=node_name, config=configs)
        # if router is of type IPVPN,
        if rtr_cr_obj.spec.type == api_router.ENUM_ROUTERSPEC_TYPE_IPVPN:
            self.add_ipvpn_config(rtr_cr_obj=rtr_cr_obj, allocations=allocations, router_id=router_id, vprn_cfg=vprn_cfg, domain_id=None)
        elif rtr_cr_obj.spec.type != api_router.ENUM_ROUTERSPEC_TYPE_SIMPLE:
            # Handle EVPN routers: check mode (IFF vs IFL)
            if self._should_use_iff_mode(rtr_cr_obj):
                # IFF mode: add backhaul interface to SBD VPLS
                self.add_backhaul_service_config(router_name=rtr_configured_name, vprn_cfg=vprn_cfg)
            else:
                # IFL mode (default): add bgp-evpn directly to VPRN
                if rtr_cr_obj.spec.type == api_router.ENUM_ROUTERSPEC_TYPE_EVPNVXLAN:
                    self._add_evpn_vxlan_cfg_ifl(rtr_cr_obj=rtr_cr_obj, vprn_cfg=vprn_cfg, allocations=allocations)
                elif rtr_cr_obj.spec.type == api_router.ENUM_ROUTERSPEC_TYPE_EVPNMPLS:
                    self._add_evpn_mpls_cfg_ifl(rtr_cr_obj=rtr_cr_obj, vprn_cfg=vprn_cfg, allocations=allocations)

        if rtr_cr_obj.spec.bgp is not None and rtr_cr_obj.spec.bgp.enabled is True:
            if bgp_spec_uses_per_address_family_policies(rtr_cr_obj.spec.bgp):
                raise e.InvalidInput(
                    'Per-address-family BGP importPolicies/exportPolicies are not supported on SR OS; '
                    'use spec.bgp.importPolicies and spec.bgp.exportPolicies, or deploy on another platform.')
            vprn_cfg['router-id'] = router_id
            vprn_cfg['autonomous-system'] = rtr_cr_obj.spec.bgp.autonomous_system
            bgp_cfg = vprn_cfg.setdefault('bgp', {
                'admin-state': 'enable',
                'router-id': router_id,
                'ebgp-default-reject-policy': {
                    'import': False,
                    'export': False
                }
            })
            if rtr_cr_obj.spec.bgp.ebgp_preference:
                bgp_cfg.setdefault('default-preference', {})['ebgp'] = rtr_cr_obj.spec.bgp.ebgp_preference
            if rtr_cr_obj.spec.bgp.ibgp_preference:
                bgp_cfg.setdefault('default-preference', {})['ibgp'] = rtr_cr_obj.spec.bgp.ibgp_preference
            if rtr_cr_obj.spec.bgp.min_wait_to_advertise_seconds:
                bgp_cfg.setdefault('convergence', {})['min-wait-to-advertise'] = rtr_cr_obj.spec.bgp.min_wait_to_advertise_seconds
            if rtr_cr_obj.spec.bgp.rapid_withdrawl is not None:
                bgp_cfg['rapid-withdrawal'] = rtr_cr_obj.spec.bgp.rapid_withdrawl

            multipath_family_list = []
            if rtr_cr_obj.spec.bgp.ipv4_unicast and rtr_cr_obj.spec.bgp.ipv4_unicast.enabled:
                if SrosUtils.get_afi_safi_name('ipv4unicast') is not None:
                    family = bgp_cfg.setdefault('family', {})
                    family.setdefault(SrosUtils.get_afi_safi_name('ipv4unicast'), True)
                    if rtr_cr_obj.spec.bgp.ipv4_unicast.advertise_ipv6_next_hops is not None:
                        log_msg(f'Got advertiseIPv6NextHops {rtr_cr_obj.spec.bgp.ipv4_unicast.advertise_ipv6_next_hops}')
                        if rtr_cr_obj.spec.bgp.ipv4_unicast.advertise_ipv6_next_hops is False:
                            bgp_cfg['advertise-ipv6-next-hops'] = {
                                "ipv4": False
                            }
                        else:
                            bgp_cfg['advertise-ipv6-next-hops'] = {
                                "ipv4": True
                            }
                    if rtr_cr_obj.spec.bgp.ipv4_unicast.multipath:
                        # Need mapping for param bgp.ipv4Unicast.multipath.allowMultipleAS on sros from PLM
                        if rtr_cr_obj.spec.bgp.ipv4_unicast.multipath.max_allowed_paths:
                            multipath_v4family_cfg = {}
                            multipath_v4family_cfg['family-type'] = 'ipv4'
                            multipath_v4family_cfg['max-paths'] = rtr_cr_obj.spec.bgp.ipv4_unicast.multipath.max_allowed_paths
                            multipath_family_list.append(multipath_v4family_cfg)
            if rtr_cr_obj.spec.bgp.ipv6_unicast and rtr_cr_obj.spec.bgp.ipv6_unicast.enabled:
                if SrosUtils.get_afi_safi_name('ipv6unicast') is not None:
                    family = bgp_cfg.setdefault('family', {})
                    family.setdefault(SrosUtils.get_afi_safi_name('ipv6unicast'), True)
                    if rtr_cr_obj.spec.bgp.ipv6_unicast.multipath:
                        # Need mapping for param bgp.ipv4Unicast.multipath.allowMultipleAS on sros from PLM
                        if rtr_cr_obj.spec.bgp.ipv6_unicast.multipath.max_allowed_paths:
                            multipath_v6family_cfg = {}
                            multipath_v6family_cfg['family-type'] = 'ipv6'
                            multipath_v6family_cfg['max-paths'] = rtr_cr_obj.spec.bgp.ipv6_unicast.multipath.max_allowed_paths
                            multipath_family_list.append(multipath_v6family_cfg)
            if len(multipath_family_list) > 0:
                bgp_cfg['multipath'] = {
                    "family": multipath_family_list
                }
            self._add_router_leaking_cfg(rtr_cr_obj=rtr_cr_obj, node_name=node_name, config=vprn_cfg)
            if rtr_cr_obj.spec.bgp.keychain:
                keychain_cr = ecfg.get_cr(schema=api_keychain.KEYCHAIN_SCHEMA, name=rtr_cr_obj.spec.bgp.keychain)
                if not keychain_cr:  # pragma: no cover
                    raise e.InvalidInput(f'keychain {rtr_cr_obj.spec.bgp.keychain} referenced cannot be resolved')
                keychain_obj = api_keychain.Keychain.from_input(keychain_cr)
                if keychain_obj.spec.keys and keychain_obj.spec.keys[0].algorithm == api_keychain.ENUM_ALGORITHM_MD5:
                    bgp_cfg['authentication-key'] = keychain_obj.spec.keys[0].authentication_key
                else:  # pragma: no cover
                    bgp_cfg['authentication-keychain'] = rtr_cr_obj.spec.bgp.keychain

            if rtr_cr_obj.spec.bgp.import_policies:
                import_policy_cfg = {}
                import_policy_cfg['policy'] = pcomm.get_policy_name_on_node_fromcrlist(rtr_cr_obj.spec.bgp.import_policies)
                bgp_cfg['import'] = import_policy_cfg
            if rtr_cr_obj.spec.bgp.export_policies:
                export_policy_cfg = {}
                export_policy_cfg['policy'] = pcomm.get_policy_name_on_node_fromcrlist(rtr_cr_obj.spec.bgp.export_policies)
                bgp_cfg['export'] = export_policy_cfg

        log_msg(f'vprn config for {rtr_cr_obj.metadata.name} : \n {json.dumps(vprn_cfg)}')
        configs.append({
            "path": f'.configure.service.vprn{{.service-name=="{rtr_configured_name}"}}',
            "config": json.dumps(vprn_cfg),
            "operation": "Create"
        })

    def _add_router_leaking_cfg(self, rtr_cr_obj: api_router.Router, node_name: str, config: dict):
        if rtr_cr_obj.spec.route_leaking is not None:
            policy_cfg = {}
            if rtr_cr_obj.spec.route_leaking.import_policy is not None:
                policy_cfg['import-grt'] = {'policy-name': [rtr_cr_obj.spec.route_leaking.import_policy]}
                EdaUtils.create_rtr_policy_deployment(policy_name=rtr_cr_obj.spec.route_leaking.import_policy, node_name=node_name)
            if rtr_cr_obj.spec.route_leaking.export_policy is not None:
                policy_cfg['export-grt'] = {'policy-name': [rtr_cr_obj.spec.route_leaking.export_policy]}
                EdaUtils.create_rtr_policy_deployment(policy_name=rtr_cr_obj.spec.route_leaking.export_policy, node_name=node_name)
            if len(policy_cfg) > 0:
                config['grt-leaking'] = policy_cfg

    def _add_ip_alias_cfg(self, rtr_cr_obj: api_router.Router, node_name: str, configs: list, allocations: dict):
        if rtr_cr_obj.spec.bgp is not None and rtr_cr_obj.spec.bgp.enabled is True:
            if rtr_cr_obj.spec.bgp.ip_alias_nexthops is not None and len(rtr_cr_obj.spec.bgp.ip_alias_nexthops) > 0:
                for idx, nh in enumerate(rtr_cr_obj.spec.bgp.ip_alias_nexthops):
                    es_name = f'es_{rtr_cr_obj.metadata.name}_{idx}'
                    es_cfg = {
                        'type': 'virtual',
                        'admin-state': 'enable',
                        'multi-homing-mode': 'all-active',
                    }
                    if nh.preferred_active_node:
                        es_cfg['multi-homing-mode'] = 'single-active'
                        pref_val = 500
                        if nh.preferred_active_node == node_name:
                            pref_val = 800
                        df_election = {
                            'manual': {
                                'preference': {'value': pref_val}
                            },
                            'service-carving-mode': 'manual'
                        }
                        es_cfg['df-election'] = df_election
                        es_cfg['ac-df-capability'] = 'exclude'

                    evi = allocations['evi']
                    es_cfg['association'] = {
                        'vprn-next-hop': [{
                            'ip-address': nh.next_hop,
                            'virtual-ranges': {
                                'evi': [{'start': evi}]
                            }
                        }]
                    }

                    esi = EdaUtils.get_esi_for_es(es_name=es_name) if nh.esi == 'auto' else nh.esi
                    es_cfg['esi'] = '0x' + esi.lower().replace(':', '')
                    configs.append({
                        "path": f'.configure.service.system.bgp.evpn.ethernet-segment{{.ethernet-segment-name=="{es_name}"}}',
                        "config": json.dumps(es_cfg),
                        "operation": "Create"})

    def _add_ip_load_balancing(self, rtr_cr_obj: api_router.Router, node_name: str, config: list):
        if rtr_cr_obj.spec.resilient_hashing and rtr_cr_obj.spec.resilient_hashing.prefixes and len(rtr_cr_obj.spec.resilient_hashing.prefixes):
            raise e.InvalidInput(f'resilientHashing configuration is not supported on SROS platforms. node "{node_name}"')
        if (rtr_cr_obj.spec.dynamic_load_balancing is not None
                and rtr_cr_obj.spec.dynamic_load_balancing.prefixes
                and len(rtr_cr_obj.spec.dynamic_load_balancing.prefixes) > 0):
            raise e.InvalidInput(f'dynamicLoadBalancing configuration is not supported on SROS platforms. node "{node_name}"')


def _nonempty_policy_list(policies):
    if policies is None or len(policies) == 0:
        return False
    for p in policies:
        if is_only_spaces(p) is False:
            return True
    return False


def bgp_spec_uses_per_address_family_policies(bgp):
    """True when any enabled AFI has importPolicies or exportPolicies set."""
    if bgp.ipv4_unicast is not None and bgp.ipv4_unicast.enabled:
        if _nonempty_policy_list(bgp.ipv4_unicast.import_policies) or _nonempty_policy_list(bgp.ipv4_unicast.export_policies):
            return True
    if bgp.ipv6_unicast is not None and bgp.ipv6_unicast.enabled:
        if _nonempty_policy_list(bgp.ipv6_unicast.import_policies) or _nonempty_policy_list(bgp.ipv6_unicast.export_policies):
            return True
    return False
