#!/usr/bin/env python3
import eda_common as eda
import utils.exceptions as e
from utils.schema import CONFIG_SCHEMA
import json
from services.intents.common.utils import EdaUtils, SrosUtils, BGP_INSTANCE_ID_1
from services.intents.common.imports import (
    bridgedomaindeployment as api_bridgedomaindepl,
    bridgedomain as api_bridgedomain,
    Y_METADATA,
    Y_NAME
)


class SrosBaseConfigHandler:
    def handle_cr(self, cr_obj: api_bridgedomaindepl.BridgeDomainDeployment, node_cr, bd_cr_obj: api_bridgedomain.BridgeDomain, allocations: dict, config_ns=None, owner_ns=None):
        node_name = node_cr[Y_METADATA][Y_NAME]
        configs = []

        # for simple bridgedomain deployment, macduplication is required to avoid any loops.
        if cr_obj.spec.type == api_bridgedomaindepl.ENUM_BRIDGEDOMAINDEPLOYMENTSPEC_TYPE_SIMPLE:
            if (bd_cr_obj.spec.mac_learning is None
                or bd_cr_obj.spec.mac_learning.enabled is False
                or bd_cr_obj.spec.mac_duplication_detection is None
                    or not bd_cr_obj.spec.mac_duplication_detection.enabled):
                raise e.MissingParameter("macLearning/macDuplicationDetection must be enabled for simple bridgedomain deployment.")

        self.add_bridgedomain_configs(bd_cr_obj=bd_cr_obj,
                                      node_name=node_name,
                                      configs=configs,
                                      allocations=allocations,
                                      deployment_type=cr_obj.spec.type,
                                      is_dc_deployment=False)

        EdaUtils.update_node_config(name=f'bddcfg-{bd_cr_obj.metadata.name}-{node_name}', node_name=node_name,
                                    configs=configs, config_ns=config_ns, owner_ns=owner_ns)

    # method to be called to get bridgedomain configs from bridgedomaininterconnect intent
    def add_bridgedomain_configs(self,
                                 bd_cr_obj: api_bridgedomain.BridgeDomain,
                                 node_name: str,
                                 configs: list,
                                 allocations: dict,
                                 deployment_type: str,
                                 is_dc_deployment: bool = False):

        self._add_nw_inst_cfg(bd_cr_obj=bd_cr_obj,
                              configs=configs,
                              allocations=allocations,
                              deployment_type=deployment_type, is_dc_deployment=is_dc_deployment)

    def _add_nw_inst_cfg(self, bd_cr_obj: api_bridgedomain.BridgeDomain, configs: list, allocations: dict, deployment_type: str, is_dc_deployment: bool):
        desc = bd_cr_obj.spec.description if bd_cr_obj.spec.description is not None else bd_cr_obj.metadata.name
        cfg_name = EdaUtils.get_bridge_domain_configured_name(bd_cr_obj=bd_cr_obj)
        config = {
            'admin-state': 'enable',
            'description': desc,
            'customer': 'eda'
        }

        if deployment_type != api_bridgedomaindepl.ENUM_BRIDGEDOMAINDEPLOYMENTSPEC_TYPE_SIMPLE and bd_cr_obj.spec.type != api_bridgedomain.ENUM_BRIDGEDOMAINSPEC_TYPE_SIMPLE:
            self._add_evpn_vxlan_cfg(bd_cr_obj=bd_cr_obj, config=config, allocations=allocations)
            self._add_evpn_mpls_cfg(bd_cr_obj=bd_cr_obj, config=config, allocations=allocations, is_dc_deployment=is_dc_deployment)
        else:
            # configure fdb mac-move instead of mac-duplication as sros support mac-dup properties inside bgp-evpn
            self._enable_mac_move(bd_cr_obj=bd_cr_obj, config=config)

        self._add_bridge_table_cfg(bd_cr_obj=bd_cr_obj, config=config)

        configs.append({
            "path": f'.configure.service.vpls{{.service-name=="{cfg_name}"}}',
            "config": json.dumps(config),
            "operation": "Create"
        })

    def _add_evpn_vxlan_cfg(self, bd_cr_obj: api_bridgedomain.BridgeDomain, config: dict, allocations: dict):
        if bd_cr_obj.spec.type == api_bridgedomain.ENUM_BRIDGEDOMAINSPEC_TYPE_EVPNVXLAN:
            vni = allocations['vni']
            evi = allocations['evi']
            import_target = allocations['importTarget']
            export_target = allocations['exportTarget']
            bgp_evpn_inst_cfg = {
                'evi': evi,
                'vxlan': [{
                    'bgp-instance': BGP_INSTANCE_ID_1,
                    'admin-state': 'enable',
                    'vxlan-instance': 1,
                    'ecmp': 8
                }],
                'routes': self._get_routes_bridge_table_cfg()
            }

            config['vxlan'] = {
                'instance': [{
                    'vxlan-instance': 1,
                    'vni': vni
                }]
            }
            config['bgp'] = [{
                'bgp-instance': BGP_INSTANCE_ID_1,
                'route-distinguisher': 'auto-rd',
                'route-target': {
                    'export': export_target,
                    'import': import_target
                },
            }]
            config['bgp-evpn'] = bgp_evpn_inst_cfg
            self._add_macDuplicationDetection_cfg(bd_cr_obj=bd_cr_obj, config=config)
            self._add_l2proxyArpNd_cfg(bd_cr_obj=bd_cr_obj, config=config)

    def _add_evpn_mpls_cfg(self, bd_cr_obj: api_bridgedomain.BridgeDomain, config, allocations: dict, is_dc_deployment: bool):
        if bd_cr_obj.spec.type == api_bridgedomain.ENUM_BRIDGEDOMAINSPEC_TYPE_EVPNMPLS:
            # EVPN MPLS only needs evi
            evi = allocations['evi']
            import_target = allocations['importTarget']
            export_target = allocations['exportTarget']
            mpls_cfg = {
                'bgp-instance': BGP_INSTANCE_ID_1,
                'admin-state': 'enable',
                'ecmp': 8,
            }
            if is_dc_deployment:
                mpls_cfg['mh-mode'] = 'access'
            if bd_cr_obj.spec.encap_options is not None and bd_cr_obj.spec.encap_options.mpls is not None:
                if bd_cr_obj.spec.encap_options.mpls.allowed_tunnel_types is not None and len(bd_cr_obj.spec.encap_options.mpls.allowed_tunnel_types) > 0:
                    resolution_filter = {}
                    for tunnel_type in bd_cr_obj.spec.encap_options.mpls.allowed_tunnel_types:
                        resolution_filter[SrosUtils.get_tunnel_type_name(tunnel_type)] = True
                    mpls_cfg['auto-bind-tunnel'] = {
                        'resolution': 'filter',
                        'resolution-filter': resolution_filter
                    }
                if bd_cr_obj.spec.encap_options.mpls.control_word is not None:
                    mpls_cfg['control-word'] = bd_cr_obj.spec.encap_options.mpls.control_word

            bgp_evpn_inst_cfg = {
                'evi': evi,
                'mpls': [mpls_cfg],
                'routes': self._get_routes_bridge_table_cfg()
            }
            config['bgp'] = [{
                'bgp-instance': BGP_INSTANCE_ID_1,
                'route-distinguisher': 'auto-rd',
                'route-target': {
                    'export': export_target,
                    'import': import_target
                },
            }]
            config['bgp-evpn'] = bgp_evpn_inst_cfg
            self._add_macDuplicationDetection_cfg(bd_cr_obj=bd_cr_obj, config=config)
            self._add_l2proxyArpNd_cfg(bd_cr_obj=bd_cr_obj, config=config)

    def _add_l2proxyArpNd_cfg(self, bd_cr_obj: api_bridgedomain.BridgeDomain, config):
        if bd_cr_obj.spec.l2proxy_arpnd:
            proxy_cfg = {
                'admin-state': 'enable',
                'table-size': bd_cr_obj.spec.l2proxy_arpnd.max_entries
            }
            if bd_cr_obj.spec.l2proxy_arpnd.dynamic_learning:
                bd_cr_obj.spec.l2proxy_arpnd.dynamic_learning.enabled
                proxy_cfg['dynamic-populate'] = bd_cr_obj.spec.l2proxy_arpnd.dynamic_learning.enabled
                if bd_cr_obj.spec.l2proxy_arpnd.dynamic_learning.aging_time_seconds is not None:
                    proxy_cfg['age-time'] = bd_cr_obj.spec.l2proxy_arpnd.dynamic_learning.aging_time_seconds
                if bd_cr_obj.spec.l2proxy_arpnd.dynamic_learning.refresh_interval_seconds is not None:
                    proxy_cfg['send-refresh'] = bd_cr_obj.spec.l2proxy_arpnd.dynamic_learning.refresh_interval_seconds

            if bd_cr_obj.spec.l2proxy_arpnd.ip_duplication is not None and bd_cr_obj.spec.l2proxy_arpnd.ip_duplication.enabled is True:
                proxy_cfg.setdefault('duplicate-detect', {
                    'hold-down-time': bd_cr_obj.spec.l2proxy_arpnd.ip_duplication.hold_down_time_minutes,
                    'num-moves': bd_cr_obj.spec.l2proxy_arpnd.ip_duplication.num_moves,
                    'window': bd_cr_obj.spec.l2proxy_arpnd.ip_duplication.monitoring_window_minutes
                })

            if bd_cr_obj.spec.l2proxy_arpnd.proxy_arp is True:
                config.setdefault('proxy-arp', proxy_cfg)
            if bd_cr_obj.spec.l2proxy_arpnd.proxy_nd is True:
                config.setdefault('proxy-nd', proxy_cfg)

    def _get_routes_bridge_table_cfg(self):
        return {
            'mac-ip': {
                'advertise': True,
                'arp-nd-only-with-fdb-advertisement': True
            }
        }

    def _add_macDuplicationDetection_cfg(self, bd_cr_obj: api_bridgedomain.BridgeDomain, config):
        if (bd_cr_obj.spec.mac_learning is not None and bd_cr_obj.spec.mac_learning.enabled is True and
                bd_cr_obj.spec.mac_duplication_detection is not None and bd_cr_obj.spec.mac_duplication_detection.enabled is True):
            mac_dupl = config['bgp-evpn'].setdefault('mac-duplication', {
                'detect': {
                    'window': bd_cr_obj.spec.mac_duplication_detection.monitoring_window_minutes,
                    'num-moves': bd_cr_obj.spec.mac_duplication_detection.num_moves
                }
            })

            if bd_cr_obj.spec.mac_duplication_detection.action == api_bridgedomain.ENUM_MACDUPLICATIONDETECTION_ACTION_BLACKHOLE:
                mac_dupl.setdefault('blackhole', True)
            else:
                mac_dupl.setdefault('retry', 'never')

    def _enable_mac_move(self, bd_cr_obj: api_bridgedomain.BridgeDomain, config):
        bridge_table_cfg = config.setdefault('fdb', {})
        bridge_table_cfg['mac-move'] = {'admin-state': 'enable'}

    def _add_bridge_table_cfg(self, bd_cr_obj: api_bridgedomain.BridgeDomain, config):
        bridge_table_cfg = config.setdefault('fdb', {})
        if bd_cr_obj.spec.mac_learning is not None and bd_cr_obj.spec.mac_learning.enabled is True:
            mac_learning_cfg = bridge_table_cfg.setdefault('mac-learning', {'learning': True})
            if bd_cr_obj.spec.mac_learning.aging_time_seconds is not None:
                mac_learning_cfg['aging'] = True
                mac_learning_cfg['local-age-time'] = bd_cr_obj.spec.mac_learning.aging_time_seconds
                mac_learning_cfg['remote-age-time'] = bd_cr_obj.spec.mac_learning.aging_time_seconds

            if bd_cr_obj.spec.mac_limit:
                bridge_table_cfg.setdefault('table', {'size': bd_cr_obj.spec.mac_limit})
