#!/usr/bin/env python3
import eda_common as eda
import utils.exceptions as e
from utils.schema import CONFIG_SCHEMA
import json
from services.intents.common.utils import SrlUtils, EdaUtils, SRL_MAC_DD_ACTION
from common.constants import DEFAULT_VXLAN_IF_INDEX, TAG_PLATFORM, Y_SPEC
from services.intents.common.imports import (
    bridgedomaindeployment as api_bridgedomaindepl,
    bridgedomain as api_bridgedomain,
    Y_METADATA,
    Y_NAME
)


class SrlBaseConfigHandler:
    def handle_cr(self, cr_obj: api_bridgedomaindepl.BridgeDomainDeployment, node_cr, bd_cr_obj: api_bridgedomain.BridgeDomain, allocations: dict, config_ns=None, owner_ns=None):
        node_name = node_cr[Y_METADATA][Y_NAME]
        node_platform = node_cr[Y_SPEC].get(TAG_PLATFORM)
        configs = []

        # for simple bridgedomain deployment, macduplication is required to avoid any loops.
        if cr_obj.spec.type == api_bridgedomaindepl.ENUM_BRIDGEDOMAINDEPLOYMENTSPEC_TYPE_SIMPLE:
            if bd_cr_obj.spec.mac_learning is False or bd_cr_obj.spec.mac_duplication_detection is None or not bd_cr_obj.spec.mac_duplication_detection.enabled:
                raise e.MissingParameter("macLearning/macDuplicationDetection must be enabled for simple bridgedomain deployment.")

        self.add_bridgedomain_configs(bd_cr_obj=bd_cr_obj,
                                      node_name=node_name,
                                      configs=configs,
                                      allocations=allocations,
                                      deployment_type=cr_obj.spec.type,
                                      is_dc_deployment=False,
                                      node_platform=node_platform)

        EdaUtils.update_node_config(name=f'bddcfg-{bd_cr_obj.metadata.name}-{node_name}', node_name=node_name,
                                    configs=configs, config_ns=config_ns, owner_ns=owner_ns)

    # method to be called to get bridgedomain configs from bridgedomaininterconnect intent
    def add_bridgedomain_configs(self,
                                 bd_cr_obj: api_bridgedomain.BridgeDomain,
                                 node_name: str,
                                 configs: list,
                                 allocations: dict,
                                 deployment_type: str,
                                 is_dc_deployment: bool = False,
                                 node_platform: str | None = None):
        if deployment_type != api_bridgedomaindepl.ENUM_BRIDGEDOMAINDEPLOYMENTSPEC_TYPE_SIMPLE and bd_cr_obj.spec.type != api_bridgedomain.ENUM_BRIDGEDOMAINSPEC_TYPE_SIMPLE:
            if bd_cr_obj.spec.type == api_bridgedomain.ENUM_BRIDGEDOMAINSPEC_TYPE_EVPNVXLAN:
                self._add_vxlan_if_cfg(configs=configs, allocations=allocations)

        self._add_nw_inst_cfg(bd_cr_obj=bd_cr_obj, configs=configs, deployment_type=deployment_type, allocations=allocations, is_dc_deployment=is_dc_deployment, node_platform=node_platform)

    def _add_vxlan_if_cfg(self, configs: list, allocations: dict):
        vni = allocations['vni']
        tunnel_index = allocations['tunnelIndex']
        configs.append(SrlUtils.get_vxlan_if_config(tunnel_index=tunnel_index, vni=vni, type='bridged'))

    def _add_nw_inst_cfg(self, bd_cr_obj: api_bridgedomain.BridgeDomain, configs: list, deployment_type: str, allocations: dict, is_dc_deployment: bool = False, node_platform: str | None = None):
        desc = bd_cr_obj.spec.description if bd_cr_obj.spec.description is not None else bd_cr_obj.metadata.name
        config = {
            'type': 'mac-vrf',
            'admin-state': 'enable',
            'description': desc,
        }

        if deployment_type != api_bridgedomaindepl.ENUM_BRIDGEDOMAINDEPLOYMENTSPEC_TYPE_SIMPLE and bd_cr_obj.spec.type != api_bridgedomain.ENUM_BRIDGEDOMAINSPEC_TYPE_SIMPLE:
            self._add_nw_evpn_vxlan_cfg(bd_cr_obj=bd_cr_obj, config=config, allocations=allocations, is_dc_deployment=is_dc_deployment, node_platform=node_platform)
            self._add_nw_evpn_mpls_cfg(bd_cr_obj=bd_cr_obj, configs=configs, config=config, allocations=allocations, is_dc_deployment=is_dc_deployment, node_platform=node_platform)

        self._add_bridge_table_cfg(bd_cr_obj=bd_cr_obj, config=config)
        cfg_name = EdaUtils.get_bridge_domain_configured_name(bd_cr_obj=bd_cr_obj)
        configs.append({
            "path": f'.network-instance{{.name=="{cfg_name}"}}',
            "config": json.dumps(config),
            "operation": "Create"
        })

    def _add_l2proxyArpNd_cfg(self, bd_cr_obj: api_bridgedomain.BridgeDomain, config):
        if bd_cr_obj.spec.l2proxy_arpnd:
            bridge_table_cfg = config.setdefault('bridge-table', {})
            proxy_cfg = {
                'admin-state': 'enable',
                'table-size': bd_cr_obj.spec.l2proxy_arpnd.max_entries
            }
            if bd_cr_obj.spec.l2proxy_arpnd.dynamic_learning:
                dynamic_leaning = proxy_cfg.setdefault('dynamic-learning', {
                    'admin-state': 'disable' if not bd_cr_obj.spec.l2proxy_arpnd.dynamic_learning.enabled else 'enable'
                })
                if bd_cr_obj.spec.l2proxy_arpnd.dynamic_learning.aging_time_seconds is not None:
                    dynamic_leaning['age-time'] = bd_cr_obj.spec.l2proxy_arpnd.dynamic_learning.aging_time_seconds
                if bd_cr_obj.spec.l2proxy_arpnd.dynamic_learning.refresh_interval_seconds is not None:
                    dynamic_leaning['send-refresh'] = bd_cr_obj.spec.l2proxy_arpnd.dynamic_learning.refresh_interval_seconds

            if bd_cr_obj.spec.l2proxy_arpnd.ip_duplication is not None and bd_cr_obj.spec.l2proxy_arpnd.ip_duplication.enabled is True:
                proxy_cfg.setdefault('ip-duplication', {
                    'hold-down-time': bd_cr_obj.spec.l2proxy_arpnd.ip_duplication.hold_down_time_minutes,
                    'num-moves': bd_cr_obj.spec.l2proxy_arpnd.ip_duplication.num_moves,
                    'monitoring-window': bd_cr_obj.spec.l2proxy_arpnd.ip_duplication.monitoring_window_minutes
                })
            if bd_cr_obj.spec.l2proxy_arpnd.proxy_arp is True:
                bridge_table_cfg.setdefault('proxy-arp', proxy_cfg)
            if bd_cr_obj.spec.l2proxy_arpnd.proxy_nd is True:
                bridge_table_cfg.setdefault('proxy-nd', proxy_cfg)

    def _get_mac_ip_adv_cfg(self):
        return {
            'advertise': True,
            'advertise-arp-nd-only-with-mac-table-entry': True
        }

    def _get_routes_bridge_table_cfg(self):
        return {
            'bridge-table': {
                'mac-ip': self._get_mac_ip_adv_cfg(),
                'inclusive-mcast': {
                    'advertise': True
                }
            }
        }

    def _add_bridge_table_cfg(self, bd_cr_obj: api_bridgedomain.BridgeDomain, config):
        if bd_cr_obj.spec.mac_learning is not None:
            bridge_table_cfg = config.setdefault('bridge-table', {})
            if bd_cr_obj.spec.mac_learning.enabled:
                mac_learning_cfg = bridge_table_cfg.setdefault('mac-learning', {'admin-state': 'enable'})
                if bd_cr_obj.spec.mac_learning.aging_time_seconds is not None:
                    mac_learning_cfg.setdefault('aging', {'admin-state': 'enable', 'age-time': bd_cr_obj.spec.mac_learning.aging_time_seconds})

                if bd_cr_obj.spec.mac_limit:
                    bridge_table_cfg.setdefault('mac-limit', {'maximum-entries': bd_cr_obj.spec.mac_limit})

                if bd_cr_obj.spec.mac_duplication_detection:
                    bridge_table_cfg.setdefault('mac-duplication', {
                        'admin-state': 'disable' if not bd_cr_obj.spec.mac_duplication_detection.enabled else 'enable',
                        'monitoring-window': bd_cr_obj.spec.mac_duplication_detection.monitoring_window_minutes,
                        'num-moves': bd_cr_obj.spec.mac_duplication_detection.num_moves,
                        'hold-down-time': bd_cr_obj.spec.mac_duplication_detection.hold_down_time_minutes,
                        'action': SRL_MAC_DD_ACTION[bd_cr_obj.spec.mac_duplication_detection.action]
                    })

    def _add_nw_evpn_vxlan_cfg(self, bd_cr_obj: api_bridgedomain.BridgeDomain, config: dict, allocations: dict, is_dc_deployment: bool = False, node_platform: str | None = None):
        if bd_cr_obj.spec.type == api_bridgedomain.ENUM_BRIDGEDOMAINSPEC_TYPE_EVPNVXLAN:
            evi = allocations['evi']
            import_target = allocations['importTarget']
            export_target = allocations['exportTarget']
            tunnel_index = allocations['tunnelIndex']
            tunnel_interface = f'vxlan{DEFAULT_VXLAN_IF_INDEX}.{tunnel_index}'
            bgp_evpn_inst_cfg = {
                'id': 1,
                'vxlan-interface': tunnel_interface,
                'evi': evi,
                'ecmp': SrlUtils.get_ecmp_value(node_platform),
                'routes': self._get_routes_bridge_table_cfg()
            }

            if is_dc_deployment:
                bgp_evpn_inst_cfg['multi-homing-mode'] = 'access'

            config['vxlan-interface'] = [{
                'name': tunnel_interface
            }]

            config['protocols'] = {
                'bgp-evpn': {
                    'bgp-instance': [bgp_evpn_inst_cfg]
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
            self._add_l2proxyArpNd_cfg(bd_cr_obj=bd_cr_obj, config=config)

    def _add_nw_evpn_mpls_cfg(self, bd_cr_obj: api_bridgedomain.BridgeDomain, configs: list, config: dict, allocations: dict, is_dc_deployment: bool = False, node_platform: str | None = None):
        if bd_cr_obj.spec.type == api_bridgedomain.ENUM_BRIDGEDOMAINSPEC_TYPE_EVPNMPLS:
            configs += SrlUtils.get_mpls_service_dynamic_label_block_config()
            # EVPN MPLS only needs evi
            evi = allocations['evi']
            import_target = allocations['importTarget']
            export_target = allocations['exportTarget']

            mpls_cfg = {}
            if bd_cr_obj.spec.encap_options is not None and bd_cr_obj.spec.encap_options.mpls is not None:
                if bd_cr_obj.spec.encap_options.mpls.allowed_tunnel_types is not None and len(bd_cr_obj.spec.encap_options.mpls.allowed_tunnel_types) > 0:
                    mpls_cfg['next-hop-resolution'] = {
                        'allowed-tunnel-types': [SrlUtils.get_tunnel_type_name(tunnel_type) for tunnel_type in bd_cr_obj.spec.encap_options.mpls.allowed_tunnel_types]
                    }
                if bd_cr_obj.spec.encap_options.mpls.control_word is not None:
                    mpls_cfg['control-word'] = bd_cr_obj.spec.encap_options.mpls.control_word

            bgp_evpn_inst_cfg = {
                'id': 1,
                'evi': evi,
                'ecmp': SrlUtils.get_ecmp_value(node_platform),
                'encapsulation-type': 'mpls',
                'mpls': mpls_cfg,
                'routes': self._get_routes_bridge_table_cfg()
            }

            if is_dc_deployment:
                bgp_evpn_inst_cfg['multi-homing-mode'] = 'access'

            config['protocols'] = {
                'bgp-evpn': {
                    'bgp-instance': [bgp_evpn_inst_cfg]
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
            self._add_l2proxyArpNd_cfg(bd_cr_obj=bd_cr_obj, config=config)


class Srl000ConfigHandler(SrlBaseConfigHandler):
    # post 25.10.1 SRL version, advertise-arp-nd-only-with-mac-table-entry is deprecated and is always true.
    # DTS495410
    def _get_mac_ip_adv_cfg(self):
        return {
            'advertise': True
        }
