#!/usr/bin/env python3
# import eda_config as ecfg
# import eda_common as eda
# import utils.schema as s
from services.intents.common.utils import VNET_LABEL, ENUM_OPER_STATE_DOWN
import eda_state as estate
from utils.state import get_state_params
from services.intents.routerstate.common import RouterStateData, RouterStateHandler
from services.intents.common.state import StateData
from services.intents.common.imports import routerstate as api_routerstate


class SrosBaseStateHandler(RouterStateHandler):
    def handle_cr(self, cr_obj: api_routerstate.RouterState, node: str) -> RouterStateData:
        rtr_configured_name = cr_obj.spec.configured_name
        self.subscribe_and_store_normdata(cr_obj=cr_obj, node=node)
        jspath = f'.node{{.name=="{node}"}}.sros.state.service.vprn{{.service-name=="{rtr_configured_name}"}}'

        state_obj = RouterStateData(network_instance_state=StateData(jspath=jspath))
        router_state = get_state_params(jspath, ['oper-state'], False)
        if router_state is not None:
            state_obj.network_instance_state.oper_state = router_state.get('oper-state', ENUM_OPER_STATE_DOWN)
        return state_obj

    def subscribe_and_store_normdata(self, cr_obj: api_routerstate.RouterState, node: str):
        rtr_name = cr_obj.metadata.name
        rtr_configured_name = cr_obj.spec.configured_name
        ipv4_state_path_pfx = f'.node{{.name=="{node}"}}.sros.state.service.vprn{{.service-name=="{rtr_configured_name}"}}.route-table.unicast.ipv4.statistics'
        ipv4_active_routes = 0
        ipv6_active_routes = 0

        ipv4_active_routes = ipv4_active_routes + self.get_node_data(f'{ipv4_state_path_pfx}.bgp')
        ipv4_active_routes = ipv4_active_routes + self.get_node_data(f'{ipv4_state_path_pfx}.host')
        ipv4_active_routes = ipv4_active_routes + self.get_node_data(f'{ipv4_state_path_pfx}.direct')

        ipv6_state_path_pfx = f'.node{{.name=="{node}"}}.sros.state.service.vprn{{.service-name=="{rtr_configured_name}"}}.route-table.unicast.ipv6.statistics'
        ipv6_active_routes = ipv6_active_routes + self.get_node_data(f'{ipv6_state_path_pfx}.bgp')
        ipv6_active_routes = ipv6_active_routes + self.get_node_data(f'{ipv6_state_path_pfx}.host')
        ipv6_active_routes = ipv6_active_routes + self.get_node_data(f'{ipv6_state_path_pfx}.direct')

        valuestr = {'totalActiveRoutes': ipv4_active_routes + ipv6_active_routes, "ipv4ActiveRoutes": ipv4_active_routes, "ipv6ActiveRoutes": ipv6_active_routes}
        if cr_obj.metadata.labels is not None and cr_obj.metadata.labels.get(VNET_LABEL, None) is not None:
            valuestr['virtualNetwork'] = cr_obj.metadata.labels.get(VNET_LABEL)
        pathstr = f'.node{{.name=="{node}"}}.normal.services_eda_nokia_com.v2.router{{.name=="{rtr_name}"}}.statistics'
        estate.update_db(path=pathstr, value=valuestr)

    def get_node_data(self, state_path: str):
        val = 0
        path_state = get_state_params(state_path, ['active-routes'], False)
        if path_state is not None:
            val = path_state.get('active-routes', 0)
        return val
