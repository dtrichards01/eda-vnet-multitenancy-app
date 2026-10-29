#!/usr/bin/env python3
import eda_common as eda
import json
from utils.schema import CONFIG_SCHEMA
from services.intents.common.utils import EdaUtils, EosUtils, DCIInfo
from common.constants import DEFAULT_RD
from services.intents.common.imports import (
    router as api_router,
    routerdeployment as api_routerdepl,
    Y_METADATA,
    Y_NAME,
)


class EosBaseConfigHandler:
    def handle_cr(self, cr_obj: api_routerdepl.RouterDeployment, node_cr, rtr_cr_obj: api_router.Router, allocations: dict):
        node_name = node_cr[Y_METADATA][Y_NAME]
        configs = []
        self.add_router_configs(rtr_cr_obj=rtr_cr_obj, node_name=node_name, allocations=allocations, configs=configs)
        eda.update_cr(schema=CONFIG_SCHEMA,
                      name=f'rtrcfg-{rtr_cr_obj.metadata.name}-{node_name}',
                      spec={'node-endpoint': node_name, 'configs': configs})

    def add_router_configs(self, rtr_cr_obj: api_router.Router, node_name: str, allocations: dict, configs: list, dci_info: DCIInfo = None):
        if rtr_cr_obj.spec.type != api_router.ENUM_ROUTERSPEC_TYPE_SIMPLE:
            self._add_vxlan_if_cfg(configs=configs, rtr_cr_obj=rtr_cr_obj, allocations=allocations)

        self._add_nw_inst_cfg(rtr_cr_obj=rtr_cr_obj,
                              node_name=node_name,
                              configs=configs,
                              allocations=allocations)

    def _add_vxlan_if_cfg(self, configs, rtr_cr_obj: api_router.Router, allocations: dict):
        vni = allocations['vni']
        vrf_name = EdaUtils.get_router_configured_name(rtr_cr_obj=rtr_cr_obj)
        EosUtils.add_default_vxlan_if_cfg(configs=configs)
        EosUtils.add_vrf_vni_cfg(configs=configs, vrf=vrf_name, vni=vni)

    def _add_nw_inst_cfg(self, rtr_cr_obj: api_router.Router, node_name: str, configs: list, allocations: dict):
        desc = rtr_cr_obj.spec.description if rtr_cr_obj.spec.description is not None else rtr_cr_obj.metadata.name
        router_id = EdaUtils.get_router_id(rtr_cr_obj=rtr_cr_obj, node_name=node_name)
        router_configured_name = EdaUtils.get_router_configured_name(rtr_cr_obj=rtr_cr_obj)
        config = {
            'name': router_configured_name,
            'config': {
                'name': router_configured_name,
                'description': desc,
                'ipv4-routing-enabled': True,
                'ipv6-routing-enabled': True,
                'type': 'L3VRF'
            },
            'table-connections': {
                'table-connection': [
                    {
                        'address-family': 'IPV4',
                        'dst-protocol': 'BGP',
                        'src-protocol': 'DIRECTLY_CONNECTED',
                        'config': {
                            'address-family': 'IPV4',
                            'dst-protocol': 'BGP',
                            'src-protocol': 'DIRECTLY_CONNECTED'
                        }
                    },
                    {
                        'address-family': 'IPV6',
                        'dst-protocol': 'BGP',
                        'src-protocol': 'DIRECTLY_CONNECTED',
                        'config': {
                            'address-family': 'IPV6',
                            'dst-protocol': 'BGP',
                            'src-protocol': 'DIRECTLY_CONNECTED'
                        }
                    }
                ]
            }
        }
        self._add_bgp_cfg(rtr_cr_obj=rtr_cr_obj, router_id=router_id, config=config, allocations=allocations)

        configs.append({
            "path": f'.network-instances.network-instance{{.name=="{router_configured_name}"}}',
            "config": json.dumps(config),
            "operation": "Create"})

    def _add_bgp_cfg(self, rtr_cr_obj: api_router.Router, router_id: str, config: dict, allocations: dict):
        if rtr_cr_obj.spec.bgp is not None and rtr_cr_obj.spec.bgp.enabled is True:
            evi = allocations['evi']
            import_target = f'{DEFAULT_RD}:{evi}' if rtr_cr_obj.spec.import_target is None else rtr_cr_obj.spec.import_target
            export_target = f'{DEFAULT_RD}:{evi}' if rtr_cr_obj.spec.export_target is None else rtr_cr_obj.spec.export_target

            bgp_cfg = {
                'identifier': "BGP",
                'name': "BGP",
                'config': {
                    'identifier': "BGP",
                    'name': "BGP"
                },
                'bgp': {
                    'global': {
                        'evpn': {
                            'export-target': [export_target],
                            'import-target': [import_target]
                        },
                        'config': {
                            'router-id': router_id
                        }
                    }
                }
            }
            config['protocols'] = {
                'protocol': [bgp_cfg]
            }
            config['config']['route-distinguisher'] = f'{router_id}:{evi}'
