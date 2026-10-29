#!/usr/bin/env python3
import eda_common as eda
import eda_config as ecfg
import json
from utils.schema import CONFIG_SCHEMA
from services.intents.common.utils import DCIInfo, EdaUtils, NxosUtils
from common.constants import DEFAULT_RD, VLAN_POOL, SCOPE_GLOBAL
from services.intents.common.imports import (
    router as api_router,
    routerdeployment as api_routerdepl,
    Y_METADATA,
    Y_NAME,
)


class NxosBaseConfigHandler:
    def handle_cr(self, cr_obj: api_routerdepl.RouterDeployment, node_cr, rtr_cr_obj: api_router.Router, allocations: dict):
        node_name = node_cr[Y_METADATA][Y_NAME]
        configs = []
        self.add_router_configs(rtr_cr_obj=rtr_cr_obj, node_name=node_name, allocations=allocations, configs=configs)
        eda.update_cr(schema=CONFIG_SCHEMA,
                      name=f'rtrcfg-{rtr_cr_obj.metadata.name}-{node_name}',
                      spec={'node-endpoint': node_name, 'configs': configs})

    def add_router_configs(self, rtr_cr_obj: api_router.Router, node_name: str, allocations: dict, configs: list, dci_info: DCIInfo = False):
        if rtr_cr_obj.spec.type != api_router.ENUM_ROUTERSPEC_TYPE_SIMPLE:
            self._add_vxlan_if_cfg(configs=configs, rtr_cr_obj=rtr_cr_obj, allocations=allocations)
        self._add_nw_inst_cfg(rtr_cr_obj=rtr_cr_obj,
                              node_name=node_name,
                              configs=configs,
                              allocations=allocations)

    def _add_vxlan_if_cfg(self, configs, rtr_cr_obj: api_router.Router, allocations: dict):
        vni = allocations['vni']
        vrf_name = EdaUtils.get_router_configured_name(rtr_cr_obj=rtr_cr_obj)
        NxosUtils.add_default_vxlan_if_cfg(configs=configs)
        NxosUtils.add_vrf_vni_cfg(configs=configs, vrf=vrf_name, vni=vni)

    def _add_nw_inst_cfg(self, rtr_cr_obj: api_router.Router, node_name: str, configs: list, allocations: dict):
        desc = rtr_cr_obj.spec.description if rtr_cr_obj.spec.description is not None else rtr_cr_obj.metadata.name
        router_id = EdaUtils.get_router_id(rtr_cr_obj=rtr_cr_obj, node_name=node_name)
        router_configured_name = EdaUtils.get_router_configured_name(rtr_cr_obj=rtr_cr_obj)
        """
        vrf context rtr1
            description rtr1-desc
            vni 200
            rd 11.0.0.5:100
            address-family ipv4 unicast
                route-target import 1:100
                route-target import 1:100 evpn
                route-target export 1:100
                route-target export 1:100 evpn
            address-family ipv6 unicast
                route-target import 1:100
                route-target import 1:100 evpn
                route-target export 1:100
                route-target export 1:100 evpn
        """
        rtr_cfg = {
            'adminState': 'admin-up',
            'descr': desc,
            'name': router_configured_name
        }

        if rtr_cr_obj.spec.bgp is not None and rtr_cr_obj.spec.bgp.enabled is True:
            evi = allocations['evi']
            vni = allocations['vni']
            import_target = f'route-target:as2-nn2:{DEFAULT_RD}:{evi}' if rtr_cr_obj.spec.import_target is None else rtr_cr_obj.spec.import_target
            export_target = f'route-target:as2-nn2:{DEFAULT_RD}:{evi}' if rtr_cr_obj.spec.export_target is None else rtr_cr_obj.spec.export_target
            rtr_cfg['encap'] = f'vxlan-{vni}'
            route_target_cfg = {
                'RttP-list': [{
                    'ent-items': {
                        'RttEntry-list': [{
                            'rtt': import_target
                        }]
                    },
                    'type': 'import'
                },
                    {
                    'ent-items': {
                        'RttEntry-list': [{
                            'rtt': export_target
                        }]
                    },
                    'type': 'export'
                }]
            }
            rtr_cfg['dom-items'] = {
                'Dom-list': [{
                    'af-items': {
                        'DomAf-list': [{
                            'ctrl-items': {
                                'AfCtrl-list': [
                                    {
                                        'rttp-items': route_target_cfg,
                                        'type': 'l2vpn-evpn'
                                    },
                                    {
                                        'rttp-items': route_target_cfg,
                                        'type': 'ipv6-ucast'
                                    },
                                ]
                            },
                            'type': 'ipv6-ucast'
                        },
                            {
                            'ctrl-items': {
                                'AfCtrl-list': [
                                    {
                                        'rttp-items': route_target_cfg,
                                        'type': 'l2vpn-evpn'
                                    },
                                    {
                                        'rttp-items': route_target_cfg,
                                        'type': 'ipv4-ucast'
                                    },
                                ]
                            },
                            'type': 'ipv4-ucast'
                        }]
                    },
                    'name': router_configured_name,
                    'rd': f'rd:ipv4-nn2:{router_id}:{evi}'
                }]
            }

        configs.append({
            "path": f'.System.inst-items.Inst-list{{.name=="{router_configured_name}"}}',
            "config": json.dumps(rtr_cfg),
            "operation": "Create"})
        """
        router bgp 104
            vrf rtr1
                address-family ipv4 unicast
                redistribute direct route-map host-svi-allow-all
                address-family ipv6 unicast
                redistribute direct route-map host-svi-allow-all
        """
        configs.append({
            "path": f'.System.bgp-items.inst-items.dom-items.Dom-list{{.name=="{router_configured_name}"}}',
            "config": json.dumps({
                'af-items': {
                    'DomAf-list': [
                        {
                            'type': 'ipv4-ucast'
                        },
                        {
                            'type': 'ipv6-ucast'
                        }
                    ]
                }
            }),
            "operation": "Create"})
        # nexus need core-facing svi
        self._add_core_svi_cfg(rtr_cr_obj=rtr_cr_obj, vni=vni, configs=configs)

    def _add_core_svi_cfg(self, rtr_cr_obj: api_router.Router, vni, configs):
        # nexus 9000v does not support l3 vni, we need to use core-facing SVI using vlan interface.
        # we will be consuming extra vlan from global pool whenever router to be deployed on nexus device.
        # allocate vlan-id from default pool
        vlan_pool_obj = ecfg.Pool(name=VLAN_POOL, scope=SCOPE_GLOBAL, type=ecfg.Pool.TYPE_INDEX)
        vlan_id = str(vlan_pool_obj.alloc(f'rtr-{rtr_cr_obj.metadata.name}'))
        if vlan_id == "1":
            # hack .. allocate again, vlan 1 is reserved.
            vlan_id = str(vlan_pool_obj.alloc(f'rtr0-{rtr_cr_obj.metadata.name}'))

        router_configured_name = EdaUtils.get_router_configured_name(rtr_cr_obj=rtr_cr_obj)

        """
        vlan <vlan-id>
            vn-segment <vni>
        """
        vlan_cfg = {
            'fabEncap': f'vlan-{vlan_id}',
            'id': vlan_id,
            'accEncap': f'vxlan-{vni}'
        }

        configs.append({
            "path": f'.System.bd-items.bd-items.BD-list{{.fabEncap=="vlan-{vlan_id}"}}',
            "config": json.dumps(vlan_cfg),
            "operation": "Create"
        })

        # Configure Core-facing SVI for VXLAN routing
        """
        interface vlan<vlan-id>
            no shutdown
            vrf member <router-name>
            ip forward
            no ip redirects
            ipv6 address use-link-local-only
            no ipv6 redirects
        """
        svi_name = f'vlan{vlan_id}'
        core_svi_cfg = {
            'id': svi_name,
            'descr': f'core-facing svi for router {router_configured_name}',
            'vlanId': vlan_id,
            'adminSt': 'up',
            'rtvrfMbr-items': {
                'tDn': f"/System/inst-items/Inst-list[name='{router_configured_name}']"
            }
        }
        configs.append({
            'path': f'.System.intf-items.svi-items.If-list{{.id=="{svi_name}"}}',
            'config': json.dumps(core_svi_cfg),
            'operation': 'Create'
        })

        # add ref to router
        svi_ref_path = f"/System/intf-items/svi-items/If-list[id='{svi_name}']"
        configs.append(NxosUtils.get_router_intf_attachment_config(ref_path=svi_ref_path, router_name=router_configured_name))

        # add address config
        v4_cfg = {
            'forward': 'enabled'
        }
        configs.append({
            'path': f'.System.ipv4-items.inst-items.dom-items.Dom-list{{.name=="{router_configured_name}"}}',
            'config': json.dumps({'name': router_configured_name}),
            'operation': 'Create'
        })
        configs.append({
            'path': f'.System.ipv4-items.inst-items.dom-items.Dom-list{{.name=="{router_configured_name}"}}.if-items.If-list{{.id=="{svi_name}"}}',
            'config': json.dumps(v4_cfg),
            'operation': 'Create'
        })

        configs.append({
            'path': f'.System.icmpv4-items.inst-items.dom-items.Dom-list{{.name=="{router_configured_name}"}}',
            'config': json.dumps({'name': router_configured_name}),
            'operation': 'Create'
        })

        configs.append({
            'path': f'.System.icmpv4-items.inst-items.dom-items.Dom-list{{.name=="{router_configured_name}"}}.if-items.If-list{{.id=="{svi_name}"}}',
            'config': json.dumps({'ctrl': 'port-unreachable'}),
            'operation': 'Create'
        })

        v6_cfg = {
            'useLinkLocalAddr': 'enabled'
        }
        configs.append({
            'path': f'.System.ipv6-items.inst-items.dom-items.Dom-list{{.name=="{router_configured_name}"}}',
            'config': json.dumps({'name': router_configured_name}),
            'operation': 'Create'
        })
        configs.append({
            'path': f'.System.ipv6-items.inst-items.dom-items.Dom-list{{.name=="{router_configured_name}"}}.if-items.If-list{{.id=="{svi_name}"}}',
            'config': json.dumps(v6_cfg),
            'operation': 'Create'
        })

        configs.append({
            'path': f'.System.icmpv6-items.inst-items.if-items.If-list{{.id=="{svi_name}"}}',
            'config': json.dumps({'ctrl': ''}),
            'operation': 'Create'
        })
