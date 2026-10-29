#!/usr/bin/env python3
import eda_state as estate
from services.intents.common.utils import (
    TAG_OPER_DOWN_REASON, ENUM_OPER_STATE_UNKNOWN,
    TAG_JSPATH, ENUM_OPER_STATE_DOWN,
    ENUM_OPER_STATE_UP
)
from utils.timestamp import get_normalized_timestamp
from services.intents.common.imports import (
    irbinterface as api_irbintf,
    vlan as api_vlan
)


class SrosBaseStateHandler:
    ENUM_VPRN_INTF_OPER_STATE_UP = 'up'

    def handle_cr(self, node_irb_if: api_irbintf.InterfaceInfo, router, vlan_ids: list):
        _path = f'service.vprn{{.service-name=="{router}"}}.interface{{.interface-name=="{node_irb_if.node_interface}"}}'
        state_jspath = f'.node{{.name=="{node_irb_if.node}"}}.{node_irb_if.operating_system}.state.{_path}'
        sub_if_state = None
        sub_if_cfg = None
        if_state_obj = node_irb_if.to_input()
        if_state_extra_params = {}
        if_state_extra_params[TAG_JSPATH] = state_jspath
        try:
            sub_if_state = next(estate.list_db(
                path=state_jspath,
                fields=[
                    'oper-state',
                    'last-oper-change'
                ]
            ))
            sub_if_cfg = next(estate.list_db(
                path=f'.node{{.name=="{node_irb_if.node}"}}.{node_irb_if.operating_system}.configure.{_path}',
                fields=['admin-state'],
            ))
        except Exception as e:  # pragma: no cover
            print('exception...', e)

        if_state_obj[api_irbintf.constants.Y_OPERATIONALSTATE] = ENUM_OPER_STATE_UNKNOWN
        if sub_if_state is not None:  # pragma: no cover
            value = sub_if_state['value']
            irb_if_oper_state = value.get('oper-state', ENUM_OPER_STATE_DOWN)
            if irb_if_oper_state == self.ENUM_VPRN_INTF_OPER_STATE_UP:
                irb_if_oper_state = ENUM_OPER_STATE_UP
            else:
                irb_if_oper_state = ENUM_OPER_STATE_DOWN
            if_state_obj[api_irbintf.constants.Y_OPERATIONALSTATE] = irb_if_oper_state
            last_change = value.get('last-oper-change', None)
            if last_change is not None:  # pragma: no cover
                if_state_obj[api_irbintf.constants.Y_LASTCHANGETIME] = get_normalized_timestamp(last_change)

        if sub_if_cfg is not None:
            if_state_obj[api_vlan.constants.Y_ENABLED] = False if sub_if_cfg['value'].get('admin-state', 'disable') == 'disable' else True
        if_state_extra_params[TAG_OPER_DOWN_REASON] = ''
        return if_state_obj, if_state_extra_params
