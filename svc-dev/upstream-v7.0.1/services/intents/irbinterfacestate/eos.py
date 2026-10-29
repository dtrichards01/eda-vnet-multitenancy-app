#!/usr/bin/env python3
from services.intents.common.utils import (
    ENUM_OPER_STATE_UNKNOWN,
    ENUM_OPER_STATE_UP,
    TAG_JSPATH
)
from utils.state import get_state_params
from services.intents.common.imports import irbinterface as api_irbintf


class EosBaseStateHandler:
    def handle_cr(self, node_irb_if: api_irbintf.InterfaceInfo, router, vlan_ids: list):
        node_os_path = f'.node{{.name=="{node_irb_if.node}"}}.{node_irb_if.operating_system}'
        intf_path = f'interfaces.interface{{.name=="{node_irb_if.node_interface}"}}'
        irb_intf_path = f'{node_os_path}.{intf_path}.config'
        if_state_obj = node_irb_if.to_input()
        if_state_extra_params = {}
        if_state_extra_params[TAG_JSPATH] = irb_intf_path
        irb_if_state = get_state_params(irb_intf_path, ['name', 'enabled'], False)
        if_state_obj[api_irbintf.constants.Y_OPERATIONALSTATE] = ENUM_OPER_STATE_UNKNOWN
        if irb_if_state is not None:
            irb_if_name = irb_if_state.get('name', '')
            if irb_if_name == node_irb_if.node_interface:
                if_state_obj[api_irbintf.constants.Y_OPERATIONALSTATE] = ENUM_OPER_STATE_UP
            # if_state_obj['enabled'] = irb_if_state.get('enabled', True)
        return if_state_obj, if_state_extra_params
