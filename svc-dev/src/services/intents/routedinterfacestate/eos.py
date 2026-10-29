from services.intents.common.utils import (
    TAG_OPER_DOWN_REASON, TAG_JSPATH,
    TAG_PARENT_ALARMS, ENUM_OPER_STATE_UNKNOWN,
    ENUM_OPER_STATE_DOWN, ENUM_OPER_STATE_UP
)
from utils.state import get_state_params
from utils.timestamp import get_timestamp_from_nanoseconds
from interfaces.intents.common.utils import get_intf_mem_down_alarm_name
from services.intents.common.imports import (
    vlan as api_vlan,
    routedinterfacestate as api_routedintfstate,
    vlanstate as api_vlanstate
)


class EosBaseStateHandler:
    ENUM_INTF_SUBINTF_OPER_STATE_UP = 'UP'

    def handle_cr(self, rtr_if_name, router, node_rtr_if: api_routedintfstate.Subinterface):
        node_os_path = f'.node{{.name=="{node_rtr_if.node}"}}.{node_rtr_if.operating_system}'
        intf_path = f'interfaces.interface{{.name=="{node_rtr_if.node_interface}"}}'
        subintf_path = f'subinterfaces.subinterface{{.index=={node_rtr_if.subinterface_index}}}'
        routed_intf_path = f'{node_os_path}.{intf_path}.{subintf_path}.state'
        if_state_obj = node_rtr_if.to_input()
        if_state_obj.pop(api_vlanstate.constants.Y_NODESUBINTERFACE, None)
        if_state_extra_params = {}
        operational_state = ENUM_OPER_STATE_UNKNOWN
        oper_down_reason = ''
        routed_if_state = get_state_params(routed_intf_path, ['oper-status', 'admin-status', 'last-change'], False)
        if routed_if_state is not None:
            oper_status = routed_if_state.get('oper-status', 'DOWN')
            if oper_status == self.ENUM_INTF_SUBINTF_OPER_STATE_UP:
                operational_state = ENUM_OPER_STATE_UP
            else:
                operational_state = ENUM_OPER_STATE_DOWN
                if_state_extra_params[TAG_OPER_DOWN_REASON] = oper_down_reason
                intf_member_down_alarm_name = get_intf_mem_down_alarm_name(node_name=node_rtr_if.node, intf_resource=node_rtr_if.interface_resource, intf_member_name=node_rtr_if.interface)
                if_state_extra_params[TAG_PARENT_ALARMS] = [intf_member_down_alarm_name] if intf_member_down_alarm_name is not None else []

            oper_down_reason = f'oper-state on node: {oper_status}'
            last_change = routed_if_state.get('last-change', None)
            if last_change is not None:
                if_state_obj[api_vlan.constants.Y_LASTCHANGETIME] = get_timestamp_from_nanoseconds(last_change)
            if_state_obj[api_vlan.constants.Y_ENABLED] = False if routed_if_state.get('admin-status', 'DOWN') == 'DOWN' else True

        if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE] = operational_state
        if_state_extra_params[TAG_JSPATH] = routed_intf_path
        return if_state_obj, if_state_extra_params
