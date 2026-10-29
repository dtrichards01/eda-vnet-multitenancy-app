#!/usr/bin/env python3
# script to handle VLAN cr
import eda_common as eda
import eda_state as estate
import utils.schema as s
from services.intents.common.utils import (
    EdaUtils, ENUM_OPER_STATE_DOWN, TAG_PARENT_ALARMS,
    TAG_JSPATH, ENUM_OPER_STATE_UNKNOWN, ENUM_OPER_STATE_DEGRADED, ENUM_OPER_STATE_UP
)
from services.intents.vlanstate.handlers import get_state_handler
import services.alarms.pysrc.alarms as afunc
from utils.timestamp import calculate_last_change
from utils.log import log_msg
from common.alarm_constants import VLAN_DOWN, VLAN_DEGRADED
from services.intents.common.imports import (
    vlanstate as api_vlanstate,
    vlan as api_vlan,
    virtualnetwork as api_vnet,
)


def process_state_cr(cr):
    log_msg('VLAN State CR:', dict=cr)
    cr_obj = api_vlanstate.VLANState.from_input(cr)
    sub_if_states = []
    uplink_if_states = []
    nodes = []
    num_subinterfaces_oper_down = 0
    num_subinterfaces_oper_up = 0
    num_subinterfaces_oper_unknown = 0
    jspaths = []
    parent_alarms = set()
    targets_affected = set()
    for subif_obj in cr_obj.spec.subinterfaces:
        state_handler = get_state_handler(subif_obj.operating_system)
        sub_if_state_obj, sub_if_state_params = state_handler.handle_cr(schema=s.VLAN_SCHEMA, resource_name=cr_obj.metadata.name, bridgeDomain=cr_obj.spec.bridge_domain_configured_name, subif_obj=subif_obj)
        nodes.append(subif_obj.node)
        if sub_if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE] == ENUM_OPER_STATE_DOWN:
            num_subinterfaces_oper_down += 1
            jspaths.append(sub_if_state_params[TAG_JSPATH])
            targets_affected.add(subif_obj.node)
            sub_if_parent_alarms = sub_if_state_params.get(TAG_PARENT_ALARMS)
            if sub_if_parent_alarms is not None:
                parent_alarms.update(sub_if_parent_alarms)
        elif sub_if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE] == ENUM_OPER_STATE_UP:
            num_subinterfaces_oper_up += 1
        elif sub_if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE] == ENUM_OPER_STATE_UNKNOWN:
            num_subinterfaces_oper_unknown += 1
        sub_if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE] = EdaUtils.get_crd_compliant_subif_oper_state(sub_if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE])
        sub_if_states.append(sub_if_state_obj)

    for uplink_obj in cr_obj.spec.uplinks:
        state_handler = get_state_handler(uplink_obj.operating_system)
        uplink_if_state_obj, uplink_if_state_params = state_handler.handle_cr(schema=s.VLAN_SCHEMA, resource_name=cr_obj.metadata.name, bridgeDomain=cr_obj.spec.bridge_domain_configured_name, subif_obj=uplink_obj)
        nodes.append(uplink_obj.node)
        if uplink_if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE] == ENUM_OPER_STATE_DOWN:
            num_subinterfaces_oper_down += 1
            jspaths.append(uplink_if_state_params[TAG_JSPATH])
            targets_affected.add(uplink_obj.node)
            uplink_parent_alarms = uplink_if_state_params.get(TAG_PARENT_ALARMS)
            if uplink_parent_alarms is not None:
                parent_alarms.update(uplink_parent_alarms)
        elif uplink_if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE] == ENUM_OPER_STATE_UP:
            num_subinterfaces_oper_up += 1
        elif uplink_if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE] == ENUM_OPER_STATE_UNKNOWN:
            num_subinterfaces_oper_unknown += 1
        uplink_if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE] = EdaUtils.get_crd_compliant_subif_oper_state(uplink_if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE])
        uplink_if_states.append(uplink_if_state_obj)

    oper_state = EdaUtils.calculate_operational_state(total_num_states=len(sub_if_states) + len(uplink_if_states), num_up_states=num_subinterfaces_oper_up,
                                                      num_down_states=num_subinterfaces_oper_down, num_unknown_states=num_subinterfaces_oper_unknown)
    vlan_alarm_name = None
    if oper_state == ENUM_OPER_STATE_DOWN:
        vlan_alarm_name = f'{VLAN_DOWN}-{cr_obj.metadata.name}'
        raise_vlan_down_alarm(alarm_name=vlan_alarm_name, resource_name=cr_obj.metadata.name,
                              jspaths=jspaths, parent_alarms=list(parent_alarms),
                              targets_affected=[{"name": target} for target in targets_affected])
    elif oper_state == ENUM_OPER_STATE_DEGRADED:
        vlan_alarm_name = f'{VLAN_DEGRADED}-{cr_obj.metadata.name}'
        raise_vlan_degraded_alarm(alarm_name=vlan_alarm_name, resource_name=cr_obj.metadata.name,
                                  jspaths=jspaths, parent_alarms=list(parent_alarms),
                                  targets_affected=[{"name": target} for target in targets_affected])

    last_change = calculate_last_change(cr_name=f'vlan-{cr_obj.metadata.name}', curr_oper_state=oper_state)

    # we need vlan id to query bridge domain state for nexus and eos
    vlan_id = cr_obj.spec.subinterfaces[0].vlan_id if len(cr_obj.spec.subinterfaces) > 0 else None

    status = {
        api_vlan.constants.Y_OPERATIONALSTATE: get_crd_compliant_vlan_oper_state(oper_state),
        api_vlan.constants.Y_LASTCHANGETIME: last_change,
        api_vlan.constants.Y_NUMSUBINTERFACES: len(sub_if_states) + len(uplink_if_states),
        api_vlan.constants.Y_NUMSUBINTERFACESOPERDOWN: num_subinterfaces_oper_down,
        api_vlan.constants.Y_SUBINTERFACES: sub_if_states
    }

    if len(uplink_if_states) > 0:
        status[api_vlan.constants.Y_UPLINKS] = uplink_if_states

    eda.update_cr(
        schema=s.VLAN_SCHEMA,
        name=cr_obj.metadata.name,
        status=status
    )

    vlan_path = f'.apps.bridgedomain{{.name=="{cr_obj.spec.bridge_domain}"}}.vlan{{.name=="{cr_obj.metadata.name}"}}'
    estate.update_db(path=f'{vlan_path}', value={
        api_vnet.constants.Y_NUMSUBINTERFACES: len(sub_if_states) + len(uplink_if_states),
        api_vnet.constants.Y_NUMSUBINTERFACESOPERDOWN: num_subinterfaces_oper_down,
        api_vnet.constants.Y_OPERATIONALSTATE: oper_state,
        api_vnet.constants.Y_NODES: [x for x in set(nodes)],
        'targetsAffected': list(targets_affected),
        api_vlan.constants.Y_VLANID: vlan_id,
        'alarmName': vlan_alarm_name
    })


def raise_vlan_down_alarm(alarm_name: str, resource_name: str, jspaths: list[str],
                          parent_alarms: list[str], targets_affected: list):
    afunc.raise_vlan_down_alarm(
        name=alarm_name,
        resource=resource_name,
        probable_cause='The VLAN will be "down" when all the sub-interfaces associated with the VLAN are down.',
        remedial_action='Confirm configuration on peer matches the speed, FEC, and any other relevant hardware properties of underlying interface.',
        jspath=jspaths,
        parent_alarm=parent_alarms,
        targets_affected=targets_affected,
    )


def raise_vlan_degraded_alarm(alarm_name: str, resource_name: str, jspaths: list[str],
                              parent_alarms: list[str], targets_affected: list):
    afunc.raise_vlan_degraded_alarm(
        name=alarm_name,
        resource=resource_name,
        probable_cause='The VLAN will be "down" when some but not all the sub-interfaces associated with the VLAN are down.',
        remedial_action='Confirm configuration on peer matches the speed, FEC, and any other relevant hardware properties of underlying interface.',
        jspath=jspaths,
        parent_alarm=parent_alarms,
        targets_affected=targets_affected,
    )


def get_crd_compliant_vlan_oper_state(oper_state: str):
    if oper_state == ENUM_OPER_STATE_UP:
        return api_vlan.ENUM_VLANSTATUS_OPERATIONAL_STATE_UP
    elif oper_state == ENUM_OPER_STATE_DOWN:
        return api_vlan.ENUM_VLANSTATUS_OPERATIONAL_STATE_DOWN
    elif oper_state == ENUM_OPER_STATE_DEGRADED:
        return api_vlan.ENUM_VLANSTATUS_OPERATIONAL_STATE_DEGRADED
    elif oper_state == ENUM_OPER_STATE_UNKNOWN:
        return api_vlan.ENUM_VLANSTATUS_OPERATIONAL_STATE_UNKNOWN
