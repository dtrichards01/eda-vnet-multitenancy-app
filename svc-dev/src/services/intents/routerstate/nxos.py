
from utils.state import get_state_params
import eda_state as estate
from services.intents.routerstate.common import RouterStateData, RouterStateHandler
from services.intents.common.state import StateData
from services.intents.common.utils import (
    VNET_LABEL,
    ENUM_OPER_STATE_DOWN
)
from services.intents.common.imports import routerstate as api_routerstate


class NxosBaseStateHandler(RouterStateHandler):
    def handle_cr(self, cr_obj: api_routerstate.RouterState, node: str) -> RouterStateData:
        rtr_name = cr_obj.spec.configured_name
        self.subscribe_and_store_normdata(cr_obj=cr_obj, node=node)
        rtr_state_path = f'.node{{.name=="{node}"}}.nxos.System.inst-items.Inst-list{{.name=="{rtr_name}"}}'
        state_obj = RouterStateData(network_instance_state=StateData(jspath=rtr_state_path))

        rtr_state = get_state_params(rtr_state_path, ['operState'], False)
        if rtr_state is not None:
            state_obj.network_instance_state.oper_state = rtr_state.get('operState', ENUM_OPER_STATE_DOWN)

        if cr_obj.spec and cr_obj.spec.vni:
            vxlan_intf_state_path = f'.node{{.name=="{node}"}}.nxos.System.eps-items.epId-items.Ep-list{{.epId==1}}.nws-items.opervni-items.OperNw-list{{.vni=={cr_obj.spec.vni}}}'
            state_obj.vxlan_intf_state = StateData(jspath=vxlan_intf_state_path)
            vxlan_tunnel_state = get_state_params(vxlan_intf_state_path, ['state'], False)

            if vxlan_tunnel_state is not None:
                state_obj.vxlan_intf_state.oper_state = (vxlan_tunnel_state.get('state', ENUM_OPER_STATE_DOWN)).lower()

        return state_obj

    def subscribe_and_store_normdata(self, cr_obj: api_routerstate.RouterState, node: str):
        rtr_configured_name = cr_obj.spec.configured_name

        ipv4_active_routes = 0
        ipv6_active_routes = 0

        ipv4_state_path = f'.node{{.name=="{node}"}}.nxos.System.urib-items.table4-items.Table4-list{{.vrfName=="{rtr_configured_name}"}}'
        path_state = get_state_params(ipv4_state_path, ['routeCount'], False)
        if path_state is not None:
            ipv4_active_routes = path_state.get('routeCount', 0)

        ipv6_state_path = f'.node{{.name=="{node}"}}.nxos.System.u6rib-items.table6-items.Table6-list{{.vrfName=="{rtr_configured_name}"}}'
        path_state = get_state_params(ipv6_state_path, ['routeCount'], False)
        if path_state is not None:
            ipv6_active_routes = path_state.get('routeCount', 0)

        valuestr = {'totalActiveRoutes': ipv4_active_routes + ipv6_active_routes, "ipv4ActiveRoutes": ipv4_active_routes, "ipv6ActiveRoutes": ipv6_active_routes}
        if cr_obj.metadata.labels is not None and cr_obj.metadata.labels.get(VNET_LABEL, None) is not None:
            valuestr['virtualNetwork'] = cr_obj.metadata.labels.get(VNET_LABEL)
        pathstr = f'.node{{.name=="{node}"}}.normal.services_eda_nokia_com.v2.router{{.name=="{cr_obj.metadata.name}"}}.statistics'
        estate.update_db(path=pathstr, value=valuestr)
