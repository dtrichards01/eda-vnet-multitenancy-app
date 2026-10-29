#!/usr/bin/env python3
import eda_state as estate
from services.intents.common.utils import VNET_LABEL, ENUM_OPER_STATE_DOWN
from common.constants import DEFAULT_VXLAN_IF_INDEX
from utils.state import get_state_params
from services.intents.routerstate.common import RouterStateData, RouterStateHandler, get_router_member_down_alarm_name
from services.intents.common.state import StateData
from services.intents.common.imports import routerstate as api_routerstate


class SrlBaseStateHandler(RouterStateHandler):
    def handle_cr(self, cr_obj: api_routerstate.RouterState, node: str) -> RouterStateData:
        rtr_configured_name = cr_obj.spec.configured_name
        self.subscribe_and_store_normdata(cr_obj=cr_obj, node=node)
        rtr_state_path = f'.node{{.name=="{node}"}}.srl.network-instance{{.name=="{rtr_configured_name}"}}'
        state_obj = RouterStateData(network_instance_state=StateData(jspath=rtr_state_path))
        rtr_state = get_state_params(rtr_state_path, ['oper-state', 'oper-down-reason'], False)
        if rtr_state is not None:
            state_obj.network_instance_state.oper_state = rtr_state.get('oper-state', ENUM_OPER_STATE_DOWN)
            state_obj.network_instance_state.oper_down_reason = rtr_state.get('oper-down-reason', '')

        if cr_obj.spec and cr_obj.spec.tunnel_index:
            vxlan_intf_name = f'vxlan{DEFAULT_VXLAN_IF_INDEX}.{cr_obj.spec.tunnel_index}'
            vxlan_intf_state_path = f'.node{{.name=="{node}"}}.srl.network-instance{{.name=="{rtr_configured_name}"}}.vxlan-interface{{.name=="{vxlan_intf_name}"}}'
            state_obj.vxlan_intf_state = StateData(jspath=vxlan_intf_state_path)
            vxlan_tunnel_state = get_state_params(vxlan_intf_state_path, ['oper-state', 'oper-down-reason'], False)
            if vxlan_tunnel_state is not None:
                state_obj.vxlan_intf_state.oper_state = vxlan_tunnel_state.get('oper-state', ENUM_OPER_STATE_DOWN)
                state_obj.vxlan_intf_state.oper_down_reason = vxlan_tunnel_state.get('oper-down-reason', '')
                if state_obj.vxlan_intf_state.oper_state == ENUM_OPER_STATE_DOWN and state_obj.network_instance_state.oper_state == ENUM_OPER_STATE_DOWN:
                    router_member_down_alarm_name = get_router_member_down_alarm_name(cr_name=cr_obj.metadata.name, node_name=node)
                    state_obj.vxlan_intf_state.parent_alarms = [router_member_down_alarm_name]

        return state_obj

    def subscribe_and_store_normdata(self, cr_obj: api_routerstate.RouterState, node: str):
        rtr_configured_name = cr_obj.spec.configured_name
        ipv4_state_path = f'.node{{.name=="{node}"}}.srl.network-instance{{.name=="{rtr_configured_name}"}}.route-table.ipv4-unicast.statistics'
        path_state = get_state_params(ipv4_state_path, ['active-routes'], False)
        ipv4_active_routes = 0
        ipv6_active_routes = 0

        if path_state is not None:
            ipv4_active_routes = path_state.get('active-routes', 0)

        ipv6_state_path = f'.node{{.name=="{node}"}}.srl.network-instance{{.name=="{rtr_configured_name}"}}.route-table.ipv6-unicast.statistics'
        path_state = get_state_params(ipv6_state_path, ['active-routes'], False)
        if path_state is not None:
            ipv6_active_routes = path_state.get('active-routes', 0)

        valuestr = {'totalActiveRoutes': ipv4_active_routes + ipv6_active_routes, "ipv4ActiveRoutes": ipv4_active_routes, "ipv6ActiveRoutes": ipv6_active_routes}
        if cr_obj.metadata.labels is not None and cr_obj.metadata.labels.get(VNET_LABEL, None) is not None:
            valuestr['virtualNetwork'] = cr_obj.metadata.labels.get(VNET_LABEL)
        pathstr = f'.node{{.name=="{node}"}}.normal.services_eda_nokia_com.v2.router{{.name=="{cr_obj.metadata.name}"}}.statistics'
        estate.update_db(path=pathstr, value=valuestr)
