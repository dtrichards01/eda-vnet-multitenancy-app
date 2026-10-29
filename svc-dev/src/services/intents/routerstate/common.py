from services.intents.common.state import StateData
from common.bfd import Peer
from common.alarm_constants import ROUTER_MEMBER_DOWN
from services.intents.common.imports import routerstate as api_routerstate


class RouterStateData:
    def __init__(
            self,
            network_instance_state: StateData,
            vxlan_intf_state: StateData = None
    ):
        self.network_instance_state = network_instance_state
        self.vxlan_intf_state = vxlan_intf_state


class RouterStateHandler:
    def handle_cr(self, cr_obj: api_routerstate.RouterState, node: str) -> RouterStateData:
        pass


def get_router_member_down_alarm_name(cr_name: str, node_name: str):
    return f'{ROUTER_MEMBER_DOWN}-{cr_name}-node-{node_name}'
