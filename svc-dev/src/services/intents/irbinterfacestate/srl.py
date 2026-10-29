#!/usr/bin/env python3
import eda_state as estate
from services.intents.common.utils import (
    TAG_OPER_DOWN_REASON, ENUM_OPER_STATE_UNKNOWN,
    ENUM_OPER_STATE_DOWN, TAG_JSPATH,
    ENUM_OPER_STATE_UP
)
from utils.timestamp import get_normalized_timestamp
from utils.state import get_state_params
from services.intents.common.imports import (
    irbinterface as api_irbintf,
    vlan as api_vlan
)


class SrlBaseStateHandler:
    ENUM_INTF_SUBINTF_OPER_STATE_UP = 'up'
    ENUM_INTF_SUBINTF_OPER_STATE_DOWN = 'down'

    def handle_cr(self, node_irb_if: api_irbintf.InterfaceInfo, router, vlan_ids: list):
        node_if = node_irb_if.node_interface.split('.')
        jspath = f'.node{{.name=="{node_irb_if.node}"}}.{node_irb_if.operating_system}.interface{{.name=="{node_if[0]}"}}.subinterface{{.index=={node_if[1]}}}'
        if_state_obj = node_irb_if.to_input()
        if_state_extra_params = {}
        if_state_extra_params[TAG_JSPATH] = jspath
        sub_if_state = get_state_params(jspath, ['admin-state', 'oper-state', 'last-change', 'oper-down-reason'], False)
        if_state_obj[api_irbintf.constants.Y_OPERATIONALSTATE] = ENUM_OPER_STATE_UNKNOWN
        if sub_if_state is not None:
            irb_if_oper_state = sub_if_state.get('oper-state', ENUM_OPER_STATE_DOWN)
            if irb_if_oper_state == self.ENUM_INTF_SUBINTF_OPER_STATE_UP:
                irb_if_oper_state = ENUM_OPER_STATE_UP
            else:
                irb_if_oper_state = ENUM_OPER_STATE_DOWN
            if_state_obj[api_irbintf.constants.Y_OPERATIONALSTATE] = irb_if_oper_state
            if_state_obj[api_vlan.constants.Y_ENABLED] = False if sub_if_state.get('admin-state', 'disable') == 'disable' else True
            last_change = sub_if_state.get('last-change', None)
            if last_change is not None:
                if_state_obj[api_irbintf.constants.Y_LASTCHANGETIME] = get_normalized_timestamp(last_change)
            if_state_extra_params[TAG_OPER_DOWN_REASON] = sub_if_state.get('oper-down-reason', '')
        return if_state_obj, if_state_extra_params
