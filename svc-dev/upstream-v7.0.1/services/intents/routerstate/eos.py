from services.intents.common.utils import (
    ENUM_OPER_STATE_UP
)
from utils.state import get_state_params
from services.intents.routerstate.common import RouterStateData
from services.intents.common.state import StateData
from services.intents.common.imports import routerstate as api_routerstate


class EosBaseStateHandler:
    def handle_cr(self, cr_obj: api_routerstate.RouterState, node: str):
        rtr_configured_name = cr_obj.spec.configured_name
        node_os_path = f'.node{{.name=="{node}"}}.eos'
        intf_path = f'network-instances.network-instance{{.name=="{rtr_configured_name}"}}'
        router_state_path = f'{node_os_path}.{intf_path}.config'

        state_obj = RouterStateData(network_instance_state=StateData(jspath=router_state_path))

        rtr_state = get_state_params(router_state_path, ['name'], False)
        if rtr_state is not None:
            rtr_instance_name = rtr_state.get('name')
            if rtr_instance_name == rtr_configured_name:
                state_obj.network_instance_state.oper_state = ENUM_OPER_STATE_UP
        return state_obj
