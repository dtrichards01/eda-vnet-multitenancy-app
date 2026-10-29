#!/usr/bin/env python3
from services.intents.common.imports import (
    routerstate as api_rtrstate,
    routerinterconnectstate as api_rtrintcstate
)
from services.intents.common.utils import BGP_INSTANCE_ID_1, BGP_INSTANCE_ID_2

from utils.state import get_state_params
import eda_state as estate
from common.constants import DEFAULT_VXLAN_IF_INDEX
from services.intents.common.state import InterconnectStateData, get_state_data


class SrlStateHandler:
    def handle_cr(self,
                  cr_obj: api_rtrintcstate.RouterInterconnectState,
                  rtr_state_obj: api_rtrstate.RouterState,
                  node_name: str) -> InterconnectStateData:
        rtr_configured_name = rtr_state_obj.spec.configured_name
        self.subscribe_and_store_normdata(intc_obj=cr_obj, rtr_state_obj=rtr_state_obj, node=node_name)
        nw_state_path = f'.node{{.name=="{node_name}"}}.srl.network-instance{{.name=="{rtr_configured_name}"}}'
        nw_state_obj = get_state_data(path=nw_state_path, fields=['oper-state', 'oper-down-reason'])

        if rtr_state_obj.spec.tunnel_index:
            vxlan_intf_name = f'vxlan{DEFAULT_VXLAN_IF_INDEX}.{rtr_state_obj.spec.tunnel_index}'
            vxlan_intf_state_path = f'.node{{.name=="{node_name}"}}.srl.network-instance{{.name=="{rtr_configured_name}"}}.vxlan-interface{{.name=="{vxlan_intf_name}"}}'
            vxlan_intf_state_obj = get_state_data(path=vxlan_intf_state_path, fields=['oper-state', 'oper-down-reason'])

        # get primary bgp instance state
        primary_bgp_instance_state_path = f'{nw_state_path}.protocols.bgp-evpn.bgp-instance{{.id=={BGP_INSTANCE_ID_1}}}'
        primary_bgp_instance_state_obj = get_state_data(path=primary_bgp_instance_state_path, fields=['oper-state', 'oper-down-reason'])

        # get interconnect bgp instance state
        interconnect_bgp_instance_state_path = f'{nw_state_path}.protocols.bgp-evpn.bgp-instance{{.id=={BGP_INSTANCE_ID_2}}}'
        interconnect_bgp_instance_state_obj = get_state_data(path=interconnect_bgp_instance_state_path, fields=['oper-state', 'oper-down-reason'])

        return InterconnectStateData(
            network_instance_state=nw_state_obj,
            vxlan_intf_state=vxlan_intf_state_obj,
            primary_bgp_instance_state=primary_bgp_instance_state_obj,
            interconnect_bgp_instance_state=interconnect_bgp_instance_state_obj
        )

    def subscribe_and_store_normdata(self, intc_obj: api_rtrintcstate.RouterInterconnectState, rtr_state_obj: api_rtrstate.RouterState, node: str):
        rtr_configured_name = rtr_state_obj.spec.configured_name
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
        pathstr = f'.node{{.name=="{node}"}}.normal.services_eda_nokia_com.v2.routerinterconnect{{.name=="{intc_obj.metadata.name}"}}.statistics'
        estate.update_db(path=pathstr, value=valuestr)
