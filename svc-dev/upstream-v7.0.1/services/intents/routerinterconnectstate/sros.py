#!/usr/bin/env python3
from services.intents.common.state import InterconnectStateData, get_state_data
from services.intents.common.imports import (
    routerstate as api_rtrstate,
    routerinterconnectstate as api_rtrintcstate
)
from utils.state import get_state_params
import eda_state as estate


class SrosStateHandler:
    def handle_cr(self,
                  cr_obj: api_rtrintcstate.RouterInterconnectState,
                  rtr_state_obj: api_rtrstate.RouterState,
                  node_name: str) -> InterconnectStateData:
        rtr_configured_name = rtr_state_obj.spec.configured_name
        self.subscribe_and_store_normdata(intc_obj=cr_obj, rtr_state_obj=rtr_state_obj, node=node_name)
        nw_state_path = f'.node{{.name=="{node_name}"}}.sros.state.service.vprn{{.service-name=="{rtr_configured_name}"}}'
        nw_state_obj = get_state_data(path=nw_state_path, fields=['oper-state', 'oper-down-reason'])

        return InterconnectStateData(
            network_instance_state=nw_state_obj
        )

    def subscribe_and_store_normdata(self, intc_obj: api_rtrintcstate.RouterInterconnectState, rtr_state_obj: api_rtrstate.RouterState, node: str):
        rtr_configured_name = rtr_state_obj.spec.configured_name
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
        pathstr = f'.node{{.name=="{node}"}}.normal.services_eda_nokia_com.v2.routerinterconnect{{.name=="{intc_obj.metadata.name}"}}.statistics'
        estate.update_db(path=pathstr, value=valuestr)

    def get_node_data(self, state_path: str):
        val = 0
        path_state = get_state_params(state_path, ['active-routes'], False)
        if path_state is not None:
            val = path_state.get('active-routes', 0)
        return val
