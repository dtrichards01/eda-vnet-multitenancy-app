#!/usr/bin/env python3
from services.intents.common.utils import (
    ENUM_OPER_STATE_UNKNOWN,
    ENUM_OPER_STATE_DOWN,
)
import eda_state as estate


class StateData:
    def __init__(
            self,
            jspath: str = '',
            oper_state: str = ENUM_OPER_STATE_UNKNOWN,
            oper_down_reason: str = '',
            parent_alarms: list[str] = []
    ):
        self.jspath = jspath
        self.oper_state = oper_state
        self.oper_down_reason = oper_down_reason
        self.parent_alarms = parent_alarms


class InterconnectStateData:
    def __init__(self,
                 network_instance_state: StateData | None = None,
                 primary_bgp_instance_state: StateData | None = None,
                 interconnect_bgp_instance_state: StateData | None = None,
                 vxlan_intf_state: StateData | None = None):
        self.network_instance_state = network_instance_state
        self.primary_bgp_instance_state = primary_bgp_instance_state
        self.interconnect_bgp_instance_state = interconnect_bgp_instance_state
        self.vxlan_intf_state = vxlan_intf_state


def get_state_data(path: str, fields: list[str]):
    state_params = None
    try:
        state_params = next(estate.list_db(
            path=path,
            fields=fields
        ))
    except Exception as e:  # pragma: no cover
        print('exception...', e)
    state_obj = StateData(jspath=path)
    if state_params is not None:
        value = state_params['value']
        if 'oper-state' in fields:
            state_obj.oper_state = value.get('oper-state', ENUM_OPER_STATE_DOWN)
        if 'oper-down-reason' in fields:
            state_obj.oper_down_reason = value.get('oper-down-reason', '')
    return state_obj
