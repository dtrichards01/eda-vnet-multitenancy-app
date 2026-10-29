#!/usr/bin/env python3
# script to handle BridgeInterfaceState cr
import eda_common as eda
import eda_state as estate
from services.intents.common.utils import (
    EdaUtils, TAG_OPER_STATE, ENUM_OPER_STATE_DOWN,
    TAG_OPER_DOWN_REASON, TAG_JSPATH, ENUM_OPER_STATE_UP, ENUM_OPER_STATE_UNKNOWN,
    ENUM_OPER_STATE_DEGRADED, TAG_PARENT_ALARMS
)
from common.alarm_constants import BRIDGE_INTF_DOWN, BRIDGE_INTF_DEGRADED
import services.alarms.pysrc.alarms as afunc
from services.intents.bridgeinterfacestate.handlers import get_state_handler
from utils.log import log_msg
from utils.timestamp import calculate_last_change
from services.intents.common.imports import (
    bridgeinterfacestate as api_bridgeintfstate,
    bridgeinterface as api_bridgeintf,
    vlan as api_vlan,
    virtualnetwork as api_vnet,
)


def process_state_cr(cr):
    log_msg('BridgeInterfaceState CR:', dict=cr)
    cr_obj = api_bridgeintfstate.BridgeInterfaceState.from_input(cr)
    sub_if_states = []
    up_sub_if_states = []
    nodes = set()
    targets_affected = set()
    num_subinterfaces_oper_down = 0
    num_subinterfaces_oper_up = 0
    num_subinterfaces_oper_unknown = 0
    parent_alarms = set()
    vendor_specific_down_reasons = ''
    jspaths = []
    node_ns = ((cr.get('metadata') or {}).get('labels') or {}).get('tenancy.dtrichards01.github.io/node-namespace')
    ns_args = {'ns': node_ns} if node_ns else {}
    for subif_obj in cr_obj.spec.subinterfaces:
        state_handler = get_state_handler(subif_obj.operating_system)
        sub_if_state_obj, sub_if_extra_params = state_handler.handle_cr(schema=api_bridgeintf.BRIDGEINTERFACE_SCHEMA, resource_name=cr_obj.metadata.name, bridgeDomain=cr_obj.spec.bridge_domain_configured_name, subif_obj=subif_obj, **ns_args)
        nodes.add(subif_obj.node)
        if sub_if_state_obj[TAG_OPER_STATE] == ENUM_OPER_STATE_DOWN:
            num_subinterfaces_oper_down += 1
            if sub_if_extra_params[TAG_OPER_DOWN_REASON]:
                vendor_specific_down_reasons += f', ({subif_obj.node},{subif_obj.interface}): {sub_if_extra_params[TAG_OPER_DOWN_REASON]}'
            jspaths.append(sub_if_extra_params[TAG_JSPATH])
            if sub_if_extra_params.get(TAG_PARENT_ALARMS):
                parent_alarms.update(sub_if_extra_params.get(TAG_PARENT_ALARMS))
            targets_affected.add(subif_obj.node)
        elif sub_if_state_obj[TAG_OPER_STATE] == ENUM_OPER_STATE_UP:
            num_subinterfaces_oper_up += 1
        elif sub_if_state_obj[TAG_OPER_STATE] == ENUM_OPER_STATE_UNKNOWN:
            num_subinterfaces_oper_unknown += 1
        sub_if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE] = EdaUtils.get_crd_compliant_subif_oper_state(sub_if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE])
        sub_if_states.append(sub_if_state_obj)

    for uplink_obj in cr_obj.spec.uplinks:
        state_handler = get_state_handler(uplink_obj.operating_system)
        uplink_if_state_obj, uplink_if_extra_params = state_handler.handle_cr(schema=api_bridgeintf.BRIDGEINTERFACE_SCHEMA, resource_name=cr_obj.metadata.name, bridgeDomain=cr_obj.spec.bridge_domain_configured_name, subif_obj=uplink_obj)
        nodes.add(uplink_obj.node)
        if uplink_if_state_obj[TAG_OPER_STATE] == ENUM_OPER_STATE_DOWN:
            num_subinterfaces_oper_down += 1
            if uplink_if_extra_params[TAG_OPER_DOWN_REASON]:
                vendor_specific_down_reasons += f', ({uplink_obj.node},{uplink_obj.interface}): {uplink_if_extra_params[TAG_OPER_DOWN_REASON]}'
            jspaths.append(uplink_if_extra_params[TAG_JSPATH])
            if uplink_if_extra_params.get(TAG_PARENT_ALARMS):
                parent_alarms.update(uplink_if_extra_params.get(TAG_PARENT_ALARMS))
            targets_affected.add(uplink_obj.node)
        elif uplink_if_state_obj[TAG_OPER_STATE] == ENUM_OPER_STATE_UP:
            num_subinterfaces_oper_up += 1
        elif uplink_if_state_obj[TAG_OPER_STATE] == ENUM_OPER_STATE_UNKNOWN:
            num_subinterfaces_oper_unknown += 1
        uplink_if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE] = EdaUtils.get_crd_compliant_subif_oper_state(uplink_if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE])
        up_sub_if_states.append(uplink_if_state_obj)

    oper_state = EdaUtils.calculate_operational_state(total_num_states=len(sub_if_states) + len(up_sub_if_states), num_up_states=num_subinterfaces_oper_up,
                                                      num_down_states=num_subinterfaces_oper_down, num_unknown_states=num_subinterfaces_oper_unknown)
    bridge_intf_alarm_name = None
    if oper_state == ENUM_OPER_STATE_DOWN:
        bridge_intf_alarm_name = f'{BRIDGE_INTF_DOWN}-{cr_obj.metadata.name}'
        raise_bridge_intf_down_alarm(alarm_name=bridge_intf_alarm_name,
                                     resource_name=cr_obj.metadata.name,
                                     vendor_specific_down_reasons=vendor_specific_down_reasons,
                                     jspaths=jspaths,
                                     parent_alarms=list(parent_alarms),
                                     targets_affected=[{"name": target} for target in targets_affected])
    elif oper_state == ENUM_OPER_STATE_DEGRADED:
        bridge_intf_alarm_name = f'{BRIDGE_INTF_DEGRADED}-{cr_obj.metadata.name}'
        raise_bridge_intf_degraded_alarm(alarm_name=bridge_intf_alarm_name,
                                         resource_name=cr_obj.metadata.name,
                                         vendor_specific_down_reasons=vendor_specific_down_reasons,
                                         jspaths=jspaths,
                                         parent_alarms=list(parent_alarms),
                                         targets_affected=[{"name": target} for target in targets_affected])

    last_change = calculate_last_change(cr_name=f'brif-{cr_obj.metadata.name}', curr_oper_state=oper_state)

    # we need vlan id to query bridge domain state for nexus and eos
    vlan_id = cr_obj.spec.subinterfaces[0].vlan_id if len(cr_obj.spec.subinterfaces) > 0 else None
    status = {
        api_bridgeintf.constants.Y_OPERATIONALSTATE: get_crd_compliant_bif_oper_state(oper_state),
        api_bridgeintf.constants.Y_LASTCHANGETIME: last_change,
        api_bridgeintf.constants.Y_SUBINTERFACES: sub_if_states,
    }

    if len(up_sub_if_states) > 0:
        status[api_bridgeintf.constants.Y_UPLINKS] = up_sub_if_states

    eda.update_cr(
        schema=api_bridgeintf.BRIDGEINTERFACE_SCHEMA,
        name=cr_obj.metadata.name,
        status=status
    )

    bif_path = f'.apps.bridgedomain{{.name=="{cr_obj.spec.bridge_domain}"}}.bridgeinterface{{.name=="{cr_obj.metadata.name}"}}'
    estate.update_db(path=f'{bif_path}', value={
        api_vnet.constants.Y_NUMSUBINTERFACES: len(sub_if_states) + len(up_sub_if_states),
        api_vnet.constants.Y_NUMSUBINTERFACESOPERDOWN: num_subinterfaces_oper_down,
        api_vnet.constants.Y_OPERATIONALSTATE: oper_state,
        api_vnet.constants.Y_NODES: list(nodes),
        'targetsAffected': list(targets_affected),
        'vlanID': vlan_id,
        'alarmName': bridge_intf_alarm_name
    })


def raise_bridge_intf_down_alarm(alarm_name: str, resource_name: str, vendor_specific_down_reasons: str,
                                 jspaths: list[str], parent_alarms: list[str], targets_affected: list):
    afunc.raise_bridge_interface_down_alarm(
        name=alarm_name,
        resource=resource_name,
        probable_cause=f'The BridgeInterface CR is "down"{vendor_specific_down_reasons}',
        remedial_action=" ".join(["Confirm configuration on peer matches the speed, FEC, and any other relevant hardware properties of this interface.",
                                  "Subsequently if issue persists a reseat of the cable into the pluggable and/or the pluggable into the physical port may remediate, or a full replacement of the pluggable and/or cable."]),
        jspath=jspaths,
        parent_alarm=parent_alarms,
        targets_affected=targets_affected,
    )


def raise_bridge_intf_degraded_alarm(alarm_name: str, resource_name: str, vendor_specific_down_reasons: str,
                                     jspaths: list[str], parent_alarms: list[str], targets_affected: list):
    afunc.raise_bridge_interface_degraded_alarm(
        name=alarm_name,
        resource=resource_name,
        probable_cause=f'The BridgeInterface CR is "degraded"{vendor_specific_down_reasons}',
        remedial_action=" ".join(["Confirm configuration on peer matches the speed, FEC, and any other relevant hardware properties of this interface.",
                                  "Subsequently if issue persists a reseat of the cable into the pluggable and/or the pluggable into the physical port may remediate, or a full replacement of the pluggable and/or cable."]),
        jspath=jspaths,
        parent_alarm=parent_alarms,
        targets_affected=targets_affected,
    )


def get_crd_compliant_bif_oper_state(oper_state: str):
    if oper_state == ENUM_OPER_STATE_UP:
        return api_bridgeintf.ENUM_BRIDGEINTERFACESTATUS_OPERATIONAL_STATE_UP
    elif oper_state == ENUM_OPER_STATE_DOWN:
        return api_bridgeintf.ENUM_BRIDGEINTERFACESTATUS_OPERATIONAL_STATE_DOWN
    elif oper_state == ENUM_OPER_STATE_DEGRADED:
        return api_bridgeintf.ENUM_BRIDGEINTERFACESTATUS_OPERATIONAL_STATE_DEGRADED
    elif oper_state == ENUM_OPER_STATE_UNKNOWN:
        return api_bridgeintf.ENUM_BRIDGEINTERFACESTATUS_OPERATIONAL_STATE_UNKNOWN
