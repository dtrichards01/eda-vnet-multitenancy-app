#!/usr/bin/env python3
import eda_common as eda
import utils.exceptions as e
from common.constants import PLATFORM_EDA
from utils.log import log_msg
from utils.timestamp import calculate_last_change
from services.intents.routerinterconnectstate.state_handlers import get_state_handler
from services.intents.common.imports import (
    routerinterconnectstate as api_rtrintcstate,
    routerinterconnect as api_rtrintc,
    routerstate as api_rtrstate
)
from services.intents.common.utils import (
    ENUM_OPER_STATE_DOWN,
    ENUM_OPER_STATE_UP,
    ENUM_OPER_STATE_UNKNOWN,
    OPER_STATE_TO_ENUM,
    EdaUtils,
)


def process_state_cr(cr):
    log_msg('RouterInterconnectState CR:', dict=cr)
    cr_obj = api_rtrintcstate.RouterInterconnectState.from_input(cr)
    rtr_namespace = cr_obj.spec.router_ref.namespace if cr_obj.spec.router_ref.namespace else cr_obj.metadata.namespace
    # get router allocations from routerstate cr
    rtr_state_cr = eda.get_cr(
        schema=api_rtrstate.ROUTERSTATE_SCHEMA,
        name=cr_obj.spec.router_ref.name,
        ns=rtr_namespace
    )
    if not rtr_state_cr:
        raise e.MissingDependency('RouterState', cr_obj.spec.router_ref.name)
    rtr_state_obj = api_rtrstate.RouterState.from_input(rtr_state_cr)
    # for all interconnect nodes, retrieve router and other status and populate router status

    nodes = []
    num_rtr_oper_down = 0
    num_rtr_oper_up = 0
    num_rtr_oper_unknown = 0
    total_rtr_states = 0
    for intc_node in cr_obj.spec.nodes:
        state_handler = get_state_handler(intc_node.operating_system)
        intc_state_data = state_handler.handle_cr(cr_obj=cr_obj, rtr_state_obj=rtr_state_obj, node_name=intc_node.name)
        nodes.append(intc_node.name)
        if intc_state_data.network_instance_state.oper_state == ENUM_OPER_STATE_DOWN:
            num_rtr_oper_down += 1
        elif intc_state_data.network_instance_state.oper_state == ENUM_OPER_STATE_UP:
            num_rtr_oper_up += 1
        elif intc_state_data.network_instance_state.oper_state == ENUM_OPER_STATE_UNKNOWN:
            num_rtr_oper_unknown += 1
        total_rtr_states += 1

    # calculate overall operational state of interconnect
    rtr_netinst_oper_state = EdaUtils.calculate_operational_state(total_num_states=total_rtr_states, num_up_states=num_rtr_oper_up,
                                                                  num_down_states=num_rtr_oper_down, num_unknown_states=num_rtr_oper_unknown)
    # calculate health score of interconnect
    # TODO
    # update interconnect status
    status = {}
    status[api_rtrintc.constants.Y_NODES] = nodes
    status[api_rtrintc.constants.Y_OPERATIONALSTATE] = OPER_STATE_TO_ENUM[rtr_netinst_oper_state]
    status[api_rtrintc.constants.Y_LASTCHANGETIME] = calculate_last_change(cr_name=f'rtrintc-{cr_obj.metadata.name}', curr_oper_state=rtr_netinst_oper_state)
    eda.update_cr(
        schema=api_rtrintc.ROUTERINTERCONNECT_SCHEMA,
        name=cr_obj.metadata.name,
        status=status
    )
