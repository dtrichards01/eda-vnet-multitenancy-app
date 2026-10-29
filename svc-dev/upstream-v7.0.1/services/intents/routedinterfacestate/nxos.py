from utils.state import get_state_params
from services.intents.common.utils import ENUM_OPER_STATE_UNKNOWN, ENUM_OPER_STATE_DOWN, ENUM_OPER_STATE_UP
from services.intents.common.utils import (
    TAG_OPER_DOWN_REASON,
    TAG_JSPATH, TAG_PARENT_ALARMS
)
from interfaces.intents.common.utils import get_intf_mem_down_alarm_name
from services.intents.common.imports import (
    vlan as api_vlan,
    vlanstate as api_vlanstate,
    routedinterfacestate as api_routedintfstate
)


class NxosBaseStateHandler:
    ENUM_ENC_ROUTED_INTF_OPER_STATE_UP = 'up'

    def handle_cr(self, rtr_if_name, router, node_rtr_if: api_routedintfstate.Subinterface):
        nw_inst_intf_name = node_rtr_if.node_interface + "." + str(node_rtr_if.subinterface_index)
        routedintf_path = f'.node{{.name=="{node_rtr_if.node}"}}.nxos.System.intf-items.encrtd-items.EncRtdIf-list{{.id=="{nw_inst_intf_name}"}}'
        if_state_obj = node_rtr_if.to_input()
        if_state_obj.pop(api_vlanstate.constants.Y_NODESUBINTERFACE, None)
        if_state_extra_params = {
            TAG_JSPATH: routedintf_path
        }
        if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE] = ENUM_OPER_STATE_UNKNOWN
        routed_if_state = get_state_params(routedintf_path, ['adminSt'], False)
        if routed_if_state is not None:
            if_state_obj[api_vlan.constants.Y_ENABLED] = False if routed_if_state.get('adminSt', 'down') == ENUM_OPER_STATE_DOWN else True

        routed_if_state = get_state_params(f'{routedintf_path}.encrtdif-items', ['operSt', 'operStQual'], False)
        if routed_if_state is not None:
            routed_intf_oper_state = routed_if_state.get('operSt', ENUM_OPER_STATE_DOWN)
            if routed_intf_oper_state == self.ENUM_ENC_ROUTED_INTF_OPER_STATE_UP:
                routed_intf_oper_state = ENUM_OPER_STATE_UP
            else:
                routed_intf_oper_state = ENUM_OPER_STATE_DOWN
            if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE] = routed_intf_oper_state
            if if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE] == ENUM_OPER_STATE_DOWN:
                # vrf shutdown brings down RoutedInterface but the operState of vrf remains up
                # so, RouterMemberDown alarm is not raised and cannot be assigned as parent-alarm here.
                intf_member_down_alarm_name = get_intf_mem_down_alarm_name(node_name=node_rtr_if.node, intf_resource=node_rtr_if.interface_resource, intf_member_name=node_rtr_if.interface)
                if_state_extra_params[TAG_PARENT_ALARMS] = [intf_member_down_alarm_name] if intf_member_down_alarm_name is not None else []

            if_state_extra_params[TAG_OPER_DOWN_REASON] = routed_if_state.get('operStQual', '')

        return if_state_obj, if_state_extra_params
