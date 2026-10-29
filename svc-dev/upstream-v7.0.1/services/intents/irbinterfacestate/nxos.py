#!/usr/bin/env python3
import eda_state as estate
from utils.state import get_state_params
from services.intents.common.utils import (
    TAG_OPER_DOWN_REASON,
    TAG_JSPATH,
    ENUM_OPER_STATE_UNKNOWN,
    ENUM_OPER_STATE_DOWN,
    ENUM_OPER_STATE_UP
)
from utils.timestamp import get_timestamp_from_seconds
from services.intents.common.imports import (
    irbinterface as api_irbintf,
    vlan as api_vlan
)


class NxosBaseStateHandler:
    def handle_cr(self, node_irb_if: api_irbintf.InterfaceInfo, router, vlan_ids: list):
        ENUM_SVI_OPER_STATE_UP = 'up'
        jspath = f'.node{{.name=="{node_irb_if.node}"}}.nxos.System.intf-items.svi-items.If-list{{.id=="vlan{vlan_ids[0]}"}}'
        if_state_obj = node_irb_if.to_input()
        if_state_extra_params = {}
        if_state_extra_params[TAG_JSPATH] = jspath
        sub_if_state = get_state_params(jspath, ['operSt'], False)
        if_state_obj[api_irbintf.constants.Y_OPERATIONALSTATE] = ENUM_OPER_STATE_UNKNOWN
        if sub_if_state is not None:
            irb_intf_oper_state = sub_if_state.get('operSt', ENUM_OPER_STATE_DOWN)
            if irb_intf_oper_state == ENUM_SVI_OPER_STATE_UP:
                irb_intf_oper_state = ENUM_OPER_STATE_UP
            else:
                irb_intf_oper_state = ENUM_OPER_STATE_DOWN
            if_state_obj[api_irbintf.constants.Y_OPERATIONALSTATE] = irb_intf_oper_state

        sub_if_state = get_state_params(f'{jspath}.svi-items', ['adminSt', 'operLastChgSec', 'operStQual'], False)
        if sub_if_state is not None:
            if_state_obj[api_vlan.constants.Y_ENABLED] = False if sub_if_state.get('adminSt', 'down') == 'down' else True
            last_change = sub_if_state.get('operLastChgSec', None)
            if last_change is not None:
                if_state_obj[api_irbintf.constants.Y_LASTCHANGETIME] = get_timestamp_from_seconds(last_change)
            if_state_extra_params[TAG_OPER_DOWN_REASON] = sub_if_state.get('operStQual', '')
        return if_state_obj, if_state_extra_params
