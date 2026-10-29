#!/usr/bin/env python3
import eda_common as eda
import json
from utils.schema import CONFIG_SCHEMA
from services.intents.common.utils import (
    SrlUtils,
    EdaUtils,
    DCIInfo,
    BGP_INSTANCE_ID_1,
    DEFAULT_ECMP
)
from common.constants import DEFAULT_VXLAN_IF_INDEX
import routingpolicies.intents.common.policycommon as pcomm
from services.intents.common.imports import (
    router as api_router,
    routerdeployment as api_routerdepl,
    Y_METADATA,
    Y_NAME,
)


class SrlBaseConfigHandler:
    def _is_mh_access_supported(self) -> bool:
        """Returns True if multi-homing-mode access is supported on ip-vrf bgp-evpn instances.

        access mode on ip-vrf bgp-evpn is only valid on SR Linux >= 26.7.1 (YANG feature
        bgp-ip-vrf-evpn-mi-mpls-vxlan). On older versions the YANG default (network) must be
        used. Subclasses for newer SR Linux versions override this to return True.
        """
        return False

    def handle_cr(self, cr_obj: api_routerdepl.RouterDeployment, node_cr, rtr_cr_obj: api_router.Router, allocations: dict):
        node_name = node_cr[Y_METADATA][Y_NAME]
        configs = []
        self.add_router_configs(rtr_cr_obj=rtr_cr_obj, node_name=node_name, allocations=allocations, configs=configs)
        eda.update_cr(schema=CONFIG_SCHEMA,
                      name=f'rtrcfg-{rtr_cr_obj.metadata.name}-{node_name}',
                      spec={'node-endpoint': node_name, 'configs': configs})

    def add_router_configs(self, rtr_cr_obj: api_router.Router, node_name: str, allocations: dict, configs: list, dci_info: DCIInfo = None):
        if rtr_cr_obj.spec.type == api_router.ENUM_ROUTERSPEC_TYPE_EVPNVXLAN:
            self._add_vxlan_if_cfg(configs=configs, allocations=allocations)

        self._add_nw_inst_cfg(rtr_cr_obj=rtr_cr_obj,
                              node_name=node_name,
                              configs=configs,
                              allocations=allocations,
                              dci_info=dci_info)

    def _add_vxlan_if_cfg(self, configs, allocations: dict):
        vni = allocations['vni']
        tunnel_index = allocations['tunnelIndex']
        configs.append(SrlUtils.get_vxlan_if_config(tunnel_index=tunnel_index, vni=vni, type='routed'))

    def _add_nw_inst_cfg(self, rtr_cr_obj: api_router.Router, node_name: str, configs: list, allocations: dict, dci_info: DCIInfo = None):
        router_id = EdaUtils.get_router_id(rtr_cr_obj=rtr_cr_obj, node_name=node_name)
        desc = rtr_cr_obj.spec.description if rtr_cr_obj.spec.description is not None else rtr_cr_obj.metadata.name
        nw_config = {
            'type': 'ip-vrf',
            'admin-state': 'enable',
            'description': desc,
            'router-id': router_id
        }
        if rtr_cr_obj.spec.type != api_router.ENUM_ROUTERSPEC_TYPE_SIMPLE:
            self._add_evpn_vxlan_cfg(rtr_cr_obj=rtr_cr_obj, config=nw_config, allocations=allocations, dci_info=dci_info)
            self._add_evpn_mpls_cfg(rtr_cr_obj=rtr_cr_obj, configs=configs, config=nw_config, allocations=allocations, dci_info=dci_info)
            self._add_ipvpn_cfg(rtr_cr_obj=rtr_cr_obj, configs=configs, config=nw_config, allocations=allocations, dci_info=dci_info)

        if dci_info is None:
            self._add_bgp_cfg(rtr_cr_obj=rtr_cr_obj, config=nw_config, router_id=router_id)
            self.add_router_leaking_cfg(rtr_cr_obj=rtr_cr_obj, node_name=node_name, config=nw_config)
            self._add_ip_load_balancing(rtr_cr_obj=rtr_cr_obj, config=nw_config)
            self._add_ip_alias_cfg(rtr_cr_obj=rtr_cr_obj,
                                   node_name=node_name,
                                   configs=configs,
                                   allocations=allocations)
        self._add_forwarding_options(rtr_cr_obj=rtr_cr_obj, config=nw_config)
        rtr_configured_name = EdaUtils.get_router_configured_name(rtr_cr_obj=rtr_cr_obj)
        configs.append({
            "path": f'.network-instance{{.name=="{rtr_configured_name}"}}',
            "config": json.dumps(nw_config),
            "operation": "Create"})

    def _add_evpn_vxlan_cfg(self, rtr_cr_obj: api_router.Router, config: dict, allocations: dict, dci_info: DCIInfo = None):
        if rtr_cr_obj.spec.type == api_router.ENUM_ROUTERSPEC_TYPE_EVPNVXLAN:
            evi = allocations['evi']
            import_target = allocations['importTarget']
            export_target = allocations['exportTarget']
            tunnel_index = allocations['tunnelIndex']
            tunnel_interface = f'vxlan{DEFAULT_VXLAN_IF_INDEX}.{tunnel_index}'
            bgp_evpn_instance_cfg = {
                'id': BGP_INSTANCE_ID_1,
                'vxlan-interface': tunnel_interface,
                'evi': evi,
                'ecmp': DEFAULT_ECMP,
                'routes': {
                    'route-table': {
                        'mac-ip': {
                            'advertise-gateway-mac': True
                        }
                    }
                }
            }
            if dci_info is not None:
                if self._is_mh_access_supported():
                    bgp_evpn_instance_cfg['multi-homing-mode'] = 'access'
                if dci_info.domain_id is not None:
                    bgp_evpn_instance_cfg['dpath-domain-id'] = dci_info.domain_id

            config['vxlan-interface'] = [{
                'name': tunnel_interface
            }]
            config['protocols'] = {
                'bgp-evpn': {
                    'bgp-instance': [bgp_evpn_instance_cfg]
                },
                'bgp-vpn': {
                    'bgp-instance': [{
                        'id': 1,
                        'route-target': {
                            'export-rt': export_target,
                            'import-rt': import_target
                        }
                    }]
                }
            }

    def _add_evpn_mpls_cfg(self, rtr_cr_obj: api_router.Router, configs: list, config: dict, allocations: dict, dci_info: DCIInfo = None):
        if rtr_cr_obj.spec.type == api_router.ENUM_ROUTERSPEC_TYPE_EVPNMPLS:
            configs += SrlUtils.get_mpls_service_dynamic_label_block_config()
            # EVPN MPLS only needs evi
            evi = allocations['evi']
            import_target = allocations['importTarget']
            export_target = allocations['exportTarget']
            mpls_cfg = {}
            if rtr_cr_obj.spec.encap_options is not None and rtr_cr_obj.spec.encap_options.mpls is not None:
                if rtr_cr_obj.spec.encap_options.mpls.allowed_tunnel_types is not None and len(rtr_cr_obj.spec.encap_options.mpls.allowed_tunnel_types) > 0:
                    mpls_cfg['next-hop-resolution'] = {
                        'allowed-tunnel-types': [SrlUtils.get_tunnel_type_name(tunnel_type) for tunnel_type in rtr_cr_obj.spec.encap_options.mpls.allowed_tunnel_types]
                    }

            bgp_evpn_inst_cfg = {
                'id': BGP_INSTANCE_ID_1,
                'evi': evi,
                'ecmp': DEFAULT_ECMP,
                'encapsulation-type': 'mpls',
                'mpls': mpls_cfg
            }

            if dci_info is not None:
                if self._is_mh_access_supported():
                    bgp_evpn_inst_cfg['multi-homing-mode'] = 'access'
                if dci_info.domain_id is not None:
                    bgp_evpn_inst_cfg['dpath-domain-id'] = dci_info.domain_id

            config['protocols'] = {
                'bgp-evpn': {
                    'bgp-instance': [bgp_evpn_inst_cfg]
                },
                'bgp-vpn': {
                    'bgp-instance': [{
                        'id': BGP_INSTANCE_ID_1,
                        'route-target': {
                            'export-rt': export_target,
                            'import-rt': import_target
                        }
                    }]
                }
            }

    def _add_ipvpn_cfg(self, rtr_cr_obj: api_router.Router, configs: list, config: dict, allocations: dict, dci_info: DCIInfo = None):
        if rtr_cr_obj.spec.type == api_router.ENUM_ROUTERSPEC_TYPE_IPVPN:
            configs += SrlUtils.get_mpls_service_dynamic_label_block_config()
            # IPVPN needs evi to derive RD
            evi = allocations['evi']
            import_target = allocations['importTarget']
            export_target = allocations['exportTarget']
            mpls_cfg = {}
            if rtr_cr_obj.spec.encap_options is not None and rtr_cr_obj.spec.encap_options.mpls is not None:
                if rtr_cr_obj.spec.encap_options.mpls.allowed_tunnel_types is not None and len(rtr_cr_obj.spec.encap_options.mpls.allowed_tunnel_types) > 0:
                    mpls_cfg['next-hop-resolution'] = {
                        'allowed-tunnel-types': [SrlUtils.get_tunnel_type_name(tunnel_type) for tunnel_type in rtr_cr_obj.spec.encap_options.mpls.allowed_tunnel_types]
                    }

            bgp_ipvpn_inst_cfg = {
                'id': BGP_INSTANCE_ID_1,
                'ecmp': DEFAULT_ECMP,
                'mpls': mpls_cfg
            }

            bgp_inst_cfg = {
                'id': 1,
                'route-target': {
                    'export-rt': export_target,
                    'import-rt': import_target
                },
                'route-distinguisher': {
                    'rd': EdaUtils.get_rd(router_id=config['router-id'], evi=evi)
                }
            }

            config['protocols'] = {
                'bgp-ipvpn': {
                    'bgp-instance': [bgp_ipvpn_inst_cfg]
                },
                'bgp-vpn': {
                    'bgp-instance': [bgp_inst_cfg]
                }
            }

    def _add_bgp_cfg(self, rtr_cr_obj: api_router.Router, config: dict, router_id: str):
        if rtr_cr_obj.spec.bgp is not None and rtr_cr_obj.spec.bgp.enabled is True:
            bgp_cfg = {
                'admin-state': 'enable',
                'router-id': router_id,
                'autonomous-system': rtr_cr_obj.spec.bgp.autonomous_system,
                'ebgp-default-policy': {
                    'export-reject-all': False,
                    'import-reject-all': False
                }
            }
            if rtr_cr_obj.spec.bgp.ebgp_preference:
                bgp_cfg.setdefault('preference', {})['ebgp'] = rtr_cr_obj.spec.bgp.ebgp_preference
            if rtr_cr_obj.spec.bgp.ibgp_preference:
                bgp_cfg.setdefault('preference', {})['ibgp'] = rtr_cr_obj.spec.bgp.ibgp_preference
            if rtr_cr_obj.spec.bgp.min_wait_to_advertise_seconds:
                bgp_cfg.setdefault('convergence', {})['min-wait-to-advertise'] = rtr_cr_obj.spec.bgp.min_wait_to_advertise_seconds
            if rtr_cr_obj.spec.bgp.rapid_withdrawl is not None:
                bgp_cfg.setdefault('route-advertisement', {})['rapid-withdrawal'] = rtr_cr_obj.spec.bgp.rapid_withdrawl
            if rtr_cr_obj.spec.bgp.wait_for_fib_install is not None:
                bgp_cfg.setdefault('route-advertisement', {})['wait-for-fib-install'] = rtr_cr_obj.spec.bgp.wait_for_fib_install
            if rtr_cr_obj.spec.bgp.keychain:
                bgp_cfg['authentication'] = {'keychain': rtr_cr_obj.spec.bgp.keychain}
            if rtr_cr_obj.spec.bgp.import_policies:
                bgp_cfg['import-policy'] = pcomm.get_policy_name_on_node_fromcrlist(rtr_cr_obj.spec.bgp.import_policies)
            if rtr_cr_obj.spec.bgp.export_policies:
                bgp_cfg['export-policy'] = pcomm.get_policy_name_on_node_fromcrlist(rtr_cr_obj.spec.bgp.export_policies)
            self._add_afi_safi_cfg(rtr_cr_obj=rtr_cr_obj, bgp_cfg=bgp_cfg)
            protocols = config.setdefault('protocols', {})
            protocols['bgp'] = bgp_cfg

    def _add_afi_safi_cfg(self, rtr_cr_obj: api_router.Router, bgp_cfg):
        afi_safi_cfg = []
        if rtr_cr_obj.spec.bgp.ipv4_unicast is not None and rtr_cr_obj.spec.bgp.ipv4_unicast.enabled:
            ipv4_unicast_cfg = {
                'admin-state': 'enable',
                'afi-safi-name': SrlUtils.get_afi_safi_name('ipv4unicast'),
            }
            ipv4_ipv4_unicast_cfg = {}
            if rtr_cr_obj.spec.bgp.ipv4_unicast.advertise_ipv6_next_hops is not None:
                ipv4_ipv4_unicast_cfg['advertise-ipv6-next-hops'] = rtr_cr_obj.spec.bgp.ipv4_unicast.advertise_ipv6_next_hops
            if rtr_cr_obj.spec.bgp.ipv4_unicast.receive_ipv6_next_hops is not None:
                ipv4_ipv4_unicast_cfg['receive-ipv6-next-hops'] = rtr_cr_obj.spec.bgp.ipv4_unicast.receive_ipv6_next_hops
            if len(ipv4_ipv4_unicast_cfg) > 0:
                ipv4_unicast_cfg['ipv4-unicast'] = ipv4_ipv4_unicast_cfg
            if rtr_cr_obj.spec.bgp.ipv4_unicast.multipath:
                ipv4_multipath_cfg = {}
                if rtr_cr_obj.spec.bgp.ipv4_unicast.multipath.allow_multiple_as or rtr_cr_obj.spec.bgp.ipv4_unicast.multipath.allow_multiple_as is False:
                    ipv4_multipath_cfg['allow-multiple-as'] = rtr_cr_obj.spec.bgp.ipv4_unicast.multipath.allow_multiple_as
                if rtr_cr_obj.spec.bgp.ipv4_unicast.multipath.max_allowed_paths:
                    self.configure_multipath(rtr_cr_obj.spec.bgp.ipv4_unicast.multipath.max_allowed_paths, maxpath_cfg=ipv4_multipath_cfg)
                if len(ipv4_multipath_cfg) > 0:
                    ipv4_unicast_cfg['multipath'] = ipv4_multipath_cfg
            if rtr_cr_obj.spec.bgp.ipv4_unicast.import_policies:
                ipv4_unicast_cfg['import-policy'] = pcomm.get_policy_name_on_node_fromcrlist(
                    rtr_cr_obj.spec.bgp.ipv4_unicast.import_policies)
            if rtr_cr_obj.spec.bgp.ipv4_unicast.export_policies:
                ipv4_unicast_cfg['export-policy'] = pcomm.get_policy_name_on_node_fromcrlist(
                    rtr_cr_obj.spec.bgp.ipv4_unicast.export_policies)
            afi_safi_cfg.append(ipv4_unicast_cfg)
        if rtr_cr_obj.spec.bgp.ipv6_unicast is not None and rtr_cr_obj.spec.bgp.ipv6_unicast.enabled:
            ipv6unicast_cfg = {
                'admin-state': 'enable',
                'afi-safi-name': SrlUtils.get_afi_safi_name('ipv6unicast'),
            }
            ipv6_multipath_cfg = {}
            if rtr_cr_obj.spec.bgp.ipv6_unicast.multipath:
                if rtr_cr_obj.spec.bgp.ipv6_unicast.multipath.allow_multiple_as or rtr_cr_obj.spec.bgp.ipv6_unicast.multipath.allow_multiple_as is False:
                    ipv6_multipath_cfg['allow-multiple-as'] = rtr_cr_obj.spec.bgp.ipv6_unicast.multipath.allow_multiple_as
                if rtr_cr_obj.spec.bgp.ipv6_unicast.multipath.max_allowed_paths:
                    self.configure_multipath(rtr_cr_obj.spec.bgp.ipv6_unicast.multipath.max_allowed_paths, maxpath_cfg=ipv6_multipath_cfg)
            if len(ipv6_multipath_cfg) > 0:
                ipv6unicast_cfg['multipath'] = ipv6_multipath_cfg
            if rtr_cr_obj.spec.bgp.ipv6_unicast.import_policies:
                ipv6unicast_cfg['import-policy'] = pcomm.get_policy_name_on_node_fromcrlist(
                    rtr_cr_obj.spec.bgp.ipv6_unicast.import_policies)
            if rtr_cr_obj.spec.bgp.ipv6_unicast.export_policies:
                ipv6unicast_cfg['export-policy'] = pcomm.get_policy_name_on_node_fromcrlist(
                    rtr_cr_obj.spec.bgp.ipv6_unicast.export_policies)
            afi_safi_cfg.append(ipv6unicast_cfg)
        if len(afi_safi_cfg) > 0:
            bgp_cfg['afi-safi'] = afi_safi_cfg

    def _add_ip_alias_cfg(self, rtr_cr_obj: api_router.Router, node_name: str, configs: list, allocations: dict):
        if rtr_cr_obj.spec.bgp is not None and rtr_cr_obj.spec.bgp.enabled is True:
            if rtr_cr_obj.spec.bgp.ip_alias_nexthops is not None and len(rtr_cr_obj.spec.bgp.ip_alias_nexthops) > 0:
                # system_bgp
                bgp_cfg = {
                    "network-instance":
                    {
                        "protocols": {
                            "evpn": {
                                "ethernet-segments": {
                                    "bgp-instance": [{"id": 1}]
                                }
                            },
                            "bgp-vpn": {
                                "bgp-instance": [{"id": 1}]
                            }
                        }
                    }
                }
                configs.append({
                    'path': '.system',
                    'operation': 'Create',
                    'config': json.dumps(bgp_cfg)
                })

                for idx, nh in enumerate(rtr_cr_obj.spec.bgp.ip_alias_nexthops):
                    es_name = f'es_{rtr_cr_obj.metadata.name}_{idx}'
                    es_cfg = {
                        'type': 'virtual',
                        'admin-state': 'enable',
                        'multi-homing-mode': 'all-active',
                        'routes': {
                            "next-hop": "use-system-ipv4-address",
                            "ethernet-segment": {
                                "originating-ip": "use-system-ipv4-address"
                            }
                        }
                    }
                    if nh.preferred_active_node:
                        es_cfg['multi-homing-mode'] = 'single-active'
                        pref_val = 500
                        if nh.preferred_active_node == node_name:
                            pref_val = 800
                        df_election = {
                            'algorithm': {
                                'type': 'preference',
                                'preference-alg': {
                                    'preference-value': pref_val,
                                    'capabilities': {'ac-df': 'exclude', 'non-revertive': False}
                                }
                            }
                        }
                        es_cfg['df-election'] = df_election

                    evi = allocations['evi']
                    es_cfg['next-hop'] = [{
                        'l3-next-hop': nh.next_hop,
                        'evi': [{
                                'start': evi
                                }]
                    }]
                    es_cfg['esi'] = EdaUtils.get_esi_for_es(es_name=es_name) if nh.esi == 'auto' else nh.esi
                    configs.append({
                        "path": f'.system.network-instance.protocols.evpn.ethernet-segments.bgp-instance{{.id==1}}.ethernet-segment{{.name=="{es_name}"}}',
                        "config": json.dumps(es_cfg),
                        "operation": "Create"})

    def add_router_leaking_cfg(self, rtr_cr_obj: api_router.Router, node_name: str, config: dict):
        if rtr_cr_obj.spec.route_leaking is not None:
            policy_cfg = {}
            if rtr_cr_obj.spec.route_leaking.import_policy is not None:
                policy_cfg['import-policy'] = rtr_cr_obj.spec.route_leaking.import_policy
                EdaUtils.create_rtr_policy_deployment(policy_name=rtr_cr_obj.spec.route_leaking.import_policy, node_name=node_name)
            if rtr_cr_obj.spec.route_leaking.export_policy is not None:
                policy_cfg['export-policy'] = rtr_cr_obj.spec.route_leaking.export_policy
                EdaUtils.create_rtr_policy_deployment(policy_name=rtr_cr_obj.spec.route_leaking.export_policy, node_name=node_name)
            if len(policy_cfg) > 0:
                config['inter-instance-policies'] = {
                    'apply-policy': policy_cfg
                }

    def _add_ip_load_balancing(self, rtr_cr_obj: api_router.Router, config: dict):
        # SRL: network-instance ip-load-balancing (resilient-hash-prefix, dynamic-load-balancing/prefix)
        ip_lb = {}
        if rtr_cr_obj.spec.resilient_hashing:
            if rtr_cr_obj.spec.resilient_hashing.prefixes and len(rtr_cr_obj.spec.resilient_hashing.prefixes):
                res_hash_pfxs = []
                for pf in rtr_cr_obj.spec.resilient_hashing.prefixes:
                    res_hash_pfxs.append({
                        'ip-prefix': pf.prefix,
                        'hash-buckets-per-path': pf.hash_buckets_per_path,
                        'max-paths': pf.max_ecmp
                    })
                ip_lb['resilient-hash-prefix'] = res_hash_pfxs

        if rtr_cr_obj.spec.dynamic_load_balancing is not None:
            dlb_prefixes = rtr_cr_obj.spec.dynamic_load_balancing.prefixes
            if dlb_prefixes and len(dlb_prefixes):
                dyn_pfxs = []
                for pfx in dlb_prefixes:
                    if not pfx:
                        continue
                    dyn_pfxs.append({'ip-prefix': pfx})
                if len(dyn_pfxs) > 0:
                    ip_lb['dynamic-load-balancing'] = {'prefix': dyn_pfxs}

        if len(ip_lb) > 0:
            config['ip-load-balancing'] = ip_lb

    def _add_forwarding_options(self, rtr_cr_obj: api_router.Router, config: dict):
        if rtr_cr_obj.spec.forwarding_options is not None:
            ip_fwd_cfg = {}
            if rtr_cr_obj.spec.forwarding_options.ipv4_rx_check is not None:
                ip_fwd_cfg['receive-ipv4-check'] = rtr_cr_obj.spec.forwarding_options.ipv4_rx_check
            if rtr_cr_obj.spec.forwarding_options.ipv6_rx_check is not None:
                ip_fwd_cfg['receive-ipv6-check'] = rtr_cr_obj.spec.forwarding_options.ipv6_rx_check
            if len(ip_fwd_cfg) > 0:
                config['ip-forwarding'] = ip_fwd_cfg

    def configure_multipath(self, max_paths: int, maxpath_cfg):
        maxpath_cfg['maximum-paths'] = max_paths


class Srl25XXConfigHandler(SrlBaseConfigHandler):
    def configure_multipath(self, max_paths: int, maxpath_cfg):
        maxpath_cfg['ebgp'] = {
            'maximum-paths': max_paths
        }
        maxpath_cfg['ibgp'] = {
            'maximum-paths': max_paths
        }


class SrlV263ConfigHandler(Srl25XXConfigHandler):
    def add_router_leaking_cfg(self, rtr_cr_obj, node_name: str, config: dict):
        if rtr_cr_obj.spec.route_leaking is not None:
            policy_cfg = {}
            if rtr_cr_obj.spec.route_leaking.import_policy is not None:
                policy_cfg['import-policy'] = [rtr_cr_obj.spec.route_leaking.import_policy]
                EdaUtils.create_rtr_policy_deployment(policy_name=rtr_cr_obj.spec.route_leaking.import_policy, node_name=node_name)
            if rtr_cr_obj.spec.route_leaking.export_policy is not None:
                policy_cfg['export-policy'] = [rtr_cr_obj.spec.route_leaking.export_policy]
                EdaUtils.create_rtr_policy_deployment(policy_name=rtr_cr_obj.spec.route_leaking.export_policy, node_name=node_name)
            if len(policy_cfg) > 0:
                config['inter-instance-policies'] = {
                    'apply-policy': policy_cfg
                }


class SrlV000ConfigHandler(SrlV263ConfigHandler):
    """Handler for SR Linux 0.0.0 (latest) and >= 26.7.1.

    Enables multi-homing-mode access on ip-vrf bgp-evpn primary instances when
    RouterInterconnect DCI is active. Required on >= 26.7.1 because the YANG
    validation enforces max-one-network across multi-instance bgp-evpn.
    """
    def _is_mh_access_supported(self) -> bool:
        return True


class Srl24XXConfigHandler(SrlBaseConfigHandler):
    pass
