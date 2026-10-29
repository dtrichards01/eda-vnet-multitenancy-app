#!/usr/bin/env python3
# script to handle RoutedInterfaceState cr
import eda_common as eda
import eda_state as estate
from utils.log import log_msg
from services.intents.common.utils import (
    EdaUtils, ENUM_OPER_STATE_DOWN, TAG_OPER_DOWN_REASON,
    TAG_JSPATH, TAG_PARENT_ALARMS, ENUM_OPER_STATE_UNKNOWN, ENUM_OPER_STATE_UP,
    ENUM_OPER_STATE_DEGRADED, AlarmUtils
)
import services.alarms.pysrc.alarms as afunc
from services.intents.routedinterfacestate.handlers import get_state_handler
from utils.timestamp import calculate_last_change
from services.intents.common.imports import (
    routedinterfacestate as api_routedintfstate,
    routedinterface as api_routedintf
)


def process_state_cr(cr):
    log_msg('RoutedInterfaceState CR:', dict=cr)
    cr_obj = api_routedintfstate.RoutedInterfaceState.from_input(cr)
    rtr_if_states = []
    num_rintf_down = 0
    num_rintf_up = 0
    num_rintf_unknown = 0
    jspaths = []
    parent_alarms = set()
    vendor_specific_down_reasons = ''
    targets_affected = set()
    if cr_obj.spec.subinterfaces:
        for node_rtr_if in cr_obj.spec.subinterfaces:
            state_handler = get_state_handler(node_rtr_if.operating_system)
            if_state_obj, if_state_extra_params = state_handler.handle_cr(rtr_if_name=cr_obj.metadata.name, router=cr_obj.spec.router_configured_name, node_rtr_if=node_rtr_if)
            if if_state_obj[api_routedintf.constants.Y_OPERATIONALSTATE] == ENUM_OPER_STATE_UNKNOWN:
                num_rintf_unknown += 1
            elif if_state_obj[api_routedintf.constants.Y_OPERATIONALSTATE] == ENUM_OPER_STATE_UP:
                num_rintf_up += 1
            elif if_state_obj[api_routedintf.constants.Y_OPERATIONALSTATE] == ENUM_OPER_STATE_DOWN:
                num_rintf_down += 1
                if if_state_extra_params[TAG_OPER_DOWN_REASON]:
                    vendor_specific_down_reasons += f', ({node_rtr_if.node},{node_rtr_if.interface}): {if_state_extra_params[TAG_OPER_DOWN_REASON]}'
                jspaths.append(if_state_extra_params[TAG_JSPATH])
                targets_affected.add(node_rtr_if.node)
                if if_state_extra_params.get(TAG_PARENT_ALARMS):
                    parent_alarms.update(if_state_extra_params.get(TAG_PARENT_ALARMS))
            if_state_obj[api_routedintf.constants.Y_OPERATIONALSTATE] = EdaUtils.get_crd_compliant_subif_oper_state(if_state_obj[api_routedintf.constants.Y_OPERATIONALSTATE])
            rtr_if_states.append(if_state_obj)

    rintf_oper_state = EdaUtils.calculate_operational_state(len(rtr_if_states), num_rintf_up, num_rintf_down, num_rintf_unknown)
    if rintf_oper_state == ENUM_OPER_STATE_DOWN:
        raise_routed_intf_down_alarm(cr_name=cr_obj.metadata.name,
                                     jspaths=jspaths,
                                     vendor_specific_down_reasons=vendor_specific_down_reasons,
                                     parent_alarms=list(parent_alarms),
                                     targets_affected=[{"name": target} for target in targets_affected])
    elif rintf_oper_state == ENUM_OPER_STATE_DEGRADED:
        raise_routed_intf_degraded_alarm(cr_name=cr_obj.metadata.name,
                                         jspaths=jspaths,
                                         vendor_specific_down_reasons=vendor_specific_down_reasons,
                                         parent_alarms=list(parent_alarms),
                                         targets_affected=[{"name": target} for target in targets_affected])

    last_change = calculate_last_change(cr_name=f'rtrif-{cr_obj.metadata.name}', curr_oper_state=rintf_oper_state)

    eda.update_cr(
        schema=api_routedintf.ROUTEDINTERFACE_SCHEMA,
        name=cr_obj.metadata.name,
        status={
            api_routedintf.constants.Y_OPERATIONALSTATE: get_crd_compliant_oper_state(rintf_oper_state),
            api_routedintf.constants.Y_LASTCHANGETIME: last_change,
            api_routedintf.constants.Y_SUBINTERFACES: rtr_if_states
        }
    )

    # add interfacename for router state
    rif_path = f'.apps.router{{.name=="{cr_obj.spec.router}"}}.routedinterface{{.name=="{cr_obj.metadata.name}"}}'
    estate.update_db(path=rif_path, value={
        api_routedintf.constants.Y_OPERATIONALSTATE: rintf_oper_state,
        "targetsAffected": list(targets_affected)
    })


def raise_routed_intf_down_alarm(cr_name: str, jspaths: str, vendor_specific_down_reasons: str,
                                 parent_alarms: list[str], targets_affected: list):
    afunc.raise_routed_interface_down_alarm(
        name=AlarmUtils.get_routed_interface_down_alarm_name(cr_name),
        resource=cr_name,
        probable_cause=f'The RoutedInterface CR is operationally "down"{vendor_specific_down_reasons}',
        remedial_action=" ".join(["Confirm configuration on peer matches the speed, FEC, and any other relevant hardware properties of this interface.",
                                  "Subsequently if issue persists a reseat of the cable into the pluggable and/or the pluggable into the physical port may remediate, or a full replacement of the pluggable and/or cable."]),
        jspath=jspaths,
        parent_alarm=parent_alarms,
        targets_affected=targets_affected
    )


def raise_routed_intf_degraded_alarm(cr_name: str, jspaths: str, vendor_specific_down_reasons: str,
                                     parent_alarms: list[str], targets_affected: list):
    afunc.raise_routed_interface_degraded_alarm(
        name=AlarmUtils.get_routed_interface_degraded_alarm_name(cr_name),
        resource=cr_name,
        probable_cause=f'The RoutedInterface CR is operationally "degraded"{vendor_specific_down_reasons}',
        remedial_action=" ".join(["Confirm configuration on peer matches the speed, FEC, and any other relevant hardware properties of this interface.",
                                  "Subsequently if issue persists a reseat of the cable into the pluggable and/or the pluggable into the physical port may remediate, or a full replacement of the pluggable and/or cable."]),
        jspath=jspaths,
        parent_alarm=parent_alarms,
        targets_affected=targets_affected,
    )


def get_crd_compliant_oper_state(oper_state: str):
    if oper_state == ENUM_OPER_STATE_UP:
        return api_routedintf.ENUM_ROUTEDINTERFACESTATUS_OPERATIONAL_STATE_UP
    elif oper_state == ENUM_OPER_STATE_DOWN:
        return api_routedintf.ENUM_ROUTEDINTERFACESTATUS_OPERATIONAL_STATE_DOWN
    elif oper_state == ENUM_OPER_STATE_DEGRADED:
        return api_routedintf.ENUM_ROUTEDINTERFACESTATUS_OPERATIONAL_STATE_DEGRADED
    elif oper_state == ENUM_OPER_STATE_UNKNOWN:
        return api_routedintf.ENUM_ROUTEDINTERFACESTATUS_OPERATIONAL_STATE_UNKNOWN
