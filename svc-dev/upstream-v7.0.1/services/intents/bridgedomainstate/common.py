#!/usr/bin/env python3
from services.intents.common.state import StateData
from common.alarm_constants import BRIDGE_DOMAIN_MEMBER_DOWN
from services.intents.common.imports import (
    bridgedomainstate as bdstate,
)


class BridgeDomainStateData:
    def __init__(
            self,
            network_instance_state: StateData,
            vxlan_intf_state: StateData = None
    ):
        self.network_instance_state = network_instance_state
        self.vxlan_intf_state = vxlan_intf_state


class BridgeDomainStateHandler:
    def handle_cr(self, cr_obj: bdstate.BridgeDomainState, node: str, vlan_ids: list) -> BridgeDomainStateData:
        pass


def get_bridge_domain_member_down_alarm_name(cr_name: str, node_name: str):
    return f'{BRIDGE_DOMAIN_MEMBER_DOWN}-{cr_name}-node-{node_name}'
