#!/usr/bin/env python3
import eda_common as eda
import utils.exceptions as e
from common.constants import PLATFORM_EDA
from utils.log import log_msg
from utils.timestamp import calculate_last_change
from services.intents.bridgedomaininterconnectstate.state_handlers import get_state_handler
from services.intents.common.imports import (
    bridgedomaininterconnectstate as api_bdintcstate,
    bridgedomaininterconnect as api_bdintc,
    bridgedomainstate as api_bdstate
)
from services.intents.common.utils import (
    ENUM_OPER_STATE_DOWN,
    ENUM_OPER_STATE_UP,
    ENUM_OPER_STATE_UNKNOWN,
    OPER_STATE_TO_ENUM,
    EdaUtils,
)


def process_state_cr(cr):
    log_msg('BridgeDomainInterconnectState CR:', dict=cr)
    intc_obj = api_bdintcstate.BridgeDomainInterconnectState.from_input(cr)
    bd_namespace = intc_obj.spec.bridge_domain_ref.namespace if intc_obj.spec.bridge_domain_ref.namespace else intc_obj.metadata.namespace
    # get bridgedomain state cr
    bd_state_cr = eda.get_cr(
        schema=api_bdstate.BRIDGEDOMAINSTATE_SCHEMA,
        name=intc_obj.spec.bridge_domain_ref.name,
        ns=bd_namespace
    )
    if not bd_state_cr:
        raise e.MissingDependency('BridgeDomainState', intc_obj.spec.bridge_domain_ref.name)
    bd_state_obj = api_bdstate.BridgeDomainState.from_input(bd_state_cr)

    nodes = []
    num_bd_oper_down = 0
    num_bd_oper_up = 0
    num_bd_oper_unknown = 0
    total_bd_states = 0
    for intc_node in intc_obj.spec.nodes:
        state_handler = get_state_handler(intc_node.operating_system)
        state_obj = state_handler.handle_cr(intc_obj=intc_obj, bd_state_obj=bd_state_obj, node_name=intc_node.name)
        nodes.append(intc_node.name)
        if state_obj.network_instance_state.oper_state == ENUM_OPER_STATE_DOWN:
            num_bd_oper_down += 1
        elif state_obj.network_instance_state.oper_state == ENUM_OPER_STATE_UP:
            num_bd_oper_up += 1
        elif state_obj.network_instance_state.oper_state == ENUM_OPER_STATE_UNKNOWN:
            num_bd_oper_unknown += 1
        total_bd_states += 1

    # calculate overall operational state of interconnect
    bd_netinst_oper_state = EdaUtils.calculate_operational_state(total_num_states=total_bd_states, num_up_states=num_bd_oper_up,
                                                                 num_down_states=num_bd_oper_down, num_unknown_states=num_bd_oper_unknown)
    # calculate health score of interconnect
    # TODO
    # update interconnect status
    status = {}
    status[api_bdintc.constants.Y_NODES] = nodes
    status[api_bdintc.constants.Y_OPERATIONALSTATE] = OPER_STATE_TO_ENUM[bd_netinst_oper_state]
    status[api_bdintc.constants.Y_LASTCHANGETIME] = calculate_last_change(cr_name=f'bdintc-{intc_obj.metadata.name}', curr_oper_state=bd_netinst_oper_state)
    eda.update_cr(
        schema=api_bdintc.BRIDGEDOMAININTERCONNECT_SCHEMA,
        name=intc_obj.metadata.name,
        status=status
    )
