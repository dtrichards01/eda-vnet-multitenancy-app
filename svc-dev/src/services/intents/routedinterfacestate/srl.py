#!/usr/bin/env python3
from utils.state import get_state_params
from services.intents.common.utils import ENUM_OPER_STATE_UNKNOWN, ENUM_OPER_STATE_DOWN, ENUM_OPER_STATE_UP
from services.intents.common.utils import (
    TAG_OPER_DOWN_REASON, TAG_JSPATH, TAG_PARENT_ALARMS,
    AlarmUtils
)
from services.intents.routedinterfacestate.common import get_router_member_down_alarm
from common.alarm_constants import SUBINTF_DOWN
from interfaces.intents.common.utils import get_intf_mem_down_alarm_name
from services.intents.common.imports import (
    routedinterfacestate as api_routedintfstate,
    vlan as api_vlan,
    vlanstate as api_vlanstate,
    routedinterface as api_routedintf
)


class SrlBaseStateHandler:
    ENUM_NETINS_INTF_OPER_STATE_UP = 'up'

    def handle_cr(self, rtr_if_name, router, node_rtr_if: api_routedintfstate.Subinterface):
        if_state_obj = node_rtr_if.to_input()
        if_state_obj.pop(api_vlanstate.constants.Y_NODESUBINTERFACE, None)
        if_state_extra_params = {}
        subif_path = f'.node{{.name=="{node_rtr_if.node}"}}.{node_rtr_if.operating_system}.interface{{.name=="{node_rtr_if.node_interface}"}}.subinterface{{.index=={node_rtr_if.subinterface_index}}}'
        sub_if_state = get_state_params(subif_path, ['admin-state', 'oper-state', 'oper-down-reason'], False)
        sub_if_alarm_name = None
        if sub_if_state is not None:
            if_state_obj[api_vlan.constants.Y_ENABLED] = False if sub_if_state.get('admin-state', 'disable') == 'disable' else True
            if sub_if_state.get('oper-state', ENUM_OPER_STATE_DOWN) == ENUM_OPER_STATE_DOWN:
                intf_member_down_alarm_name = get_intf_mem_down_alarm_name(node_name=node_rtr_if.node, intf_resource=node_rtr_if.interface_resource, intf_member_name=node_rtr_if.interface)
                sub_if_alarm_name = f'{SUBINTF_DOWN}-{node_rtr_if.node}-{node_rtr_if.interface}-vlan-{node_rtr_if.vlan_id}'
                AlarmUtils.raise_subinterfacedown_alarm(schema=api_routedintf.ROUTEDINTERFACE_SCHEMA,
                                                        resource_name=rtr_if_name,
                                                        alarm_name=sub_if_alarm_name,
                                                        node_name=node_rtr_if.node,
                                                        jspath=subif_path,
                                                        oper_down_reason=sub_if_state.get('oper-down-reason', ''),
                                                        parent_alarms=[intf_member_down_alarm_name] if intf_member_down_alarm_name is not None else [])

        routed_intf_down_parent_alarms = []
        nw_inst_intf_name = node_rtr_if.node_interface + "." + str(node_rtr_if.subinterface_index)
        routedintf_path = f'.node{{.name=="{node_rtr_if.node}"}}.{node_rtr_if.operating_system}.network-instance{{.name=="{router}"}}.interface{{.name=="{nw_inst_intf_name}"}}'
        if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE] = ENUM_OPER_STATE_UNKNOWN
        routed_if_state = get_state_params(routedintf_path, ['oper-state', 'oper-down-reason'], False)
        if routed_if_state is not None:
            routed_if_oper_state = routed_if_state.get('oper-state', ENUM_OPER_STATE_DOWN)
            if routed_if_oper_state == self.ENUM_NETINS_INTF_OPER_STATE_UP:
                routed_if_oper_state = ENUM_OPER_STATE_UP
            else:
                routed_if_oper_state = ENUM_OPER_STATE_DOWN
            if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE] = routed_if_oper_state
            if_state_extra_params[TAG_OPER_DOWN_REASON] = routed_if_state.get('oper-down-reason', '')
            if routed_if_oper_state == ENUM_OPER_STATE_DOWN:
                router_member_down_alarm_name = get_router_member_down_alarm(router_name=router, node_name=node_rtr_if.node)
                if router_member_down_alarm_name is not None:
                    routed_intf_down_parent_alarms.append(router_member_down_alarm_name)
                if sub_if_alarm_name is not None:
                    routed_intf_down_parent_alarms.append(sub_if_alarm_name)
        if_state_extra_params[TAG_JSPATH] = routedintf_path
        if_state_extra_params[TAG_PARENT_ALARMS] = routed_intf_down_parent_alarms
        return if_state_obj, if_state_extra_params
