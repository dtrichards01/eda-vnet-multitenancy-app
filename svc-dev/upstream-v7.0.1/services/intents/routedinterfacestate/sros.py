#!/usr/bin/env python3
from services.intents.common.utils import (
    TAG_OPER_DOWN_REASON, TAG_JSPATH, TAG_PARENT_ALARMS
)
from utils.state import get_state_params
from common.constants import UNKNOWN
from services.intents.common.utils import ENUM_OPER_STATE_DOWN, ENUM_OPER_STATE_UP, ENUM_OPER_STATE_UNKNOWN
from services.intents.routedinterfacestate.common import get_router_member_down_alarm
from interfaces.intents.common.utils import get_intf_mem_down_alarm_name
from services.intents.common.imports import (
    routedinterfacestate as api_routedintfstate,
    vlan as api_vlan,
    vlanstate as api_vlanstate
)


class SrosBaseStateHandler:
    ENUM_VPRN_INTF_SAP_OPER_STATE_UP = 'up'

    def handle_cr(self, rtr_if_name, router, node_rtr_if: api_routedintfstate.Subinterface):
        if_state_obj = node_rtr_if.to_input()
        if_state_obj.pop(api_vlanstate.constants.Y_NODESUBINTERFACE, None)
        if_state_extra_params = {}

        routed_intf_path = f'service.vprn{{.service-name=="{router}"}}.interface{{.interface-name=="{rtr_if_name}"}}.sap{{.sap-id=="{node_rtr_if.node_interface}:{node_rtr_if.vlan_id}"}}'
        routed_intf_cfg_jspath = f'.node{{.name=="{node_rtr_if.node}"}}.{node_rtr_if.operating_system}.configure.{routed_intf_path}'
        sub_if_cfg = get_state_params(path=routed_intf_cfg_jspath, field_list=['admin-state'], isleaflist=False)
        if sub_if_cfg is not None:
            if_state_obj[api_vlan.constants.Y_ENABLED] = False if sub_if_cfg.get('admin-state', 'disable') == 'disable' else True

        routed_intf_state_jspath = f'.node{{.name=="{node_rtr_if.node}"}}.{node_rtr_if.operating_system}.state.{routed_intf_path}'
        sub_if_state = get_state_params(path=routed_intf_state_jspath, field_list=['oper-state', 'oper-flags'], isleaflist=False)
        if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE] = UNKNOWN
        routed_intf_down_parent_alarms = []
        if sub_if_state is not None:
            routed_intf_oper_state = sub_if_state.get('oper-state', ENUM_OPER_STATE_DOWN)
            if routed_intf_oper_state == self.ENUM_VPRN_INTF_SAP_OPER_STATE_UP:
                routed_intf_oper_state = ENUM_OPER_STATE_UP
            else:
                routed_intf_oper_state = ENUM_OPER_STATE_DOWN
            if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE] = routed_intf_oper_state
            if if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE] == ENUM_OPER_STATE_DOWN:
                router_member_down_alarm_name = get_router_member_down_alarm(router_name=router, node_name=node_rtr_if.node)
                if router_member_down_alarm_name is not None:
                    routed_intf_down_parent_alarms.append(router_member_down_alarm_name)
                intf_member_down_alarm_name = get_intf_mem_down_alarm_name(node_name=node_rtr_if.node, intf_resource=node_rtr_if.interface_resource, intf_member_name=node_rtr_if.interface)
                if intf_member_down_alarm_name is not None:
                    routed_intf_down_parent_alarms.append(intf_member_down_alarm_name)
            if_state_extra_params[TAG_OPER_DOWN_REASON] = sub_if_state.get('oper-flags', '')
        if_state_extra_params[TAG_JSPATH] = routed_intf_state_jspath
        if_state_extra_params[TAG_PARENT_ALARMS] = routed_intf_down_parent_alarms
        return if_state_obj, if_state_extra_params
