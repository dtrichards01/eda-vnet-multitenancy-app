#!/usr/bin/env python3
# script to handle VirtualNetworkState cr
import eda_common as eda
import eda_state as estate
from utils.log import log_msg
import services.alarms.pysrc.alarms as afunc
import services.alarms.pysrc.constants as aconst
from services.intents.common.utils import (
    EdaUtils, ENUM_OPER_STATE_UP,
    ENUM_OPER_STATE_DOWN, ENUM_OPER_STATE_UNKNOWN,
    ENUM_OPER_STATE_DEGRADED
)
from utils.timestamp import calculate_last_change
from services.intents.common.imports import (
    virtualnetworkstate as api_vnetstate,
    virtualnetwork as api_vnet
)


def process_state_cr(cr):
    log_msg('VirtualNetworkState CR:', dict=cr)
    cr_obj = api_vnetstate.VirtualNetworkState.from_input(cr)

    agg_numSubInterfaces = 0
    agg_numSubInterfacesOperDown = 0
    numIRBInterfaces = 0
    numIRBInterfacesOperDown = 0
    numRoutedInterfaces = 0
    numRoutedInterfacesOperDown = 0
    numBGPPeers = 0
    numBGPPeersOperDown = 0
    numOSPFInterfaces = 0
    numOSPFInterfacesOperDown = 0
    numISISInterfaces = 0
    numISISInterfacesOperDown = 0
    nodes = set()
    targets_affected = set()
    parent_alarms = []
    num_oper_down_states = 0
    num_oper_up_states = 0
    num_oper_unknown_states = 0
    total_states = 0
    if cr_obj.spec.bridge_domains:
        for bd in cr_obj.spec.bridge_domains:
            try:
                bd_status = next(estate.list_db(
                    path=f'.apps.bridgedomain{{.name=="{bd}"}}.status',
                    fields=[
                        '**'
                    ]
                ))
            except:  # noqa  # pragma: no cover
                print(f'**exception during getting bridgedomain status {bd}')
                bd_status = None

            if bd_status is not None:
                value = bd_status['value']
                if value.get('alarmName'):
                    parent_alarms.append(value.get('alarmName'))
                if value.get('targetsAffected'):
                    targets_affected.update(value.get('targetsAffected'))
                agg_numSubInterfaces = agg_numSubInterfaces + value.get(api_vnet.constants.Y_NUMSUBINTERFACES, 0)
                agg_numSubInterfacesOperDown = agg_numSubInterfacesOperDown + value.get(api_vnet.constants.Y_NUMSUBINTERFACESOPERDOWN, 0)
                nodes.update(value.get(api_vnet.constants.Y_NODES, []))
                if value[api_vnet.constants.Y_OPERATIONALSTATE] == ENUM_OPER_STATE_UP:
                    num_oper_up_states += 1
                elif value[api_vnet.constants.Y_OPERATIONALSTATE] == ENUM_OPER_STATE_DOWN:
                    num_oper_down_states += 1
                elif value[api_vnet.constants.Y_OPERATIONALSTATE] == ENUM_OPER_STATE_UNKNOWN:
                    num_oper_unknown_states += 1
                total_states += 1

    if cr_obj.spec.routers:
        for rtr in cr_obj.spec.routers:
            try:
                rtr_status = next(estate.list_db(
                    path=f'.apps.router{{.name=="{rtr}"}}.status',
                    fields=[
                        '**'
                    ]
                ))
            except:  # noqa  # pragma: no cover
                print(f'**exception during getting router status {rtr}')
                rtr_status = None

            if rtr_status is not None:
                value = rtr_status['value']
                if value.get('alarmName'):
                    parent_alarms.append(value.get('alarmName'))
                if value.get('targetsAffected'):
                    targets_affected.update(value.get('targetsAffected'))
                nodes.update(value.get(api_vnet.constants.Y_NODES, []))
                if value[api_vnet.constants.Y_OPERATIONALSTATE] == ENUM_OPER_STATE_UP:
                    num_oper_up_states += 1
                elif value[api_vnet.constants.Y_OPERATIONALSTATE] == ENUM_OPER_STATE_DOWN:
                    num_oper_down_states += 1
                elif value[api_vnet.constants.Y_OPERATIONALSTATE] == ENUM_OPER_STATE_UNKNOWN:
                    num_oper_unknown_states += 1
                total_states += 1
                numIRBInterfaces = numIRBInterfaces + value.get(api_vnet.constants.Y_NUMIRBINTERFACES, 0)
                numIRBInterfacesOperDown = numIRBInterfacesOperDown + value.get(api_vnet.constants.Y_NUMIRBINTERFACESOPERDOWN, 0)
                numRoutedInterfaces = numRoutedInterfaces + value.get(api_vnet.constants.Y_NUMROUTEDINTERFACES, 0)
                numRoutedInterfacesOperDown = numRoutedInterfacesOperDown + value.get(api_vnet.constants.Y_NUMROUTEDINTERFACESOPERDOWN, 0)
                numBGPPeers = numBGPPeers + value.get(api_vnet.constants.Y_NUMBGPPEERS, 0)
                numBGPPeersOperDown = numBGPPeersOperDown + value.get(api_vnet.constants.Y_NUMBGPPEERSOPERDOWN, 0)
                numOSPFInterfaces = numOSPFInterfaces + value.get(api_vnet.constants.Y_NUMOSPFINTERFACES, 0)
                numOSPFInterfacesOperDown = numOSPFInterfacesOperDown + value.get(api_vnet.constants.Y_NUMOSPFINTERFACESOPERDOWN, 0)
                numISISInterfaces = numISISInterfaces + value.get(api_vnet.constants.Y_NUMISISINTERFACES, 0)
                numISISInterfacesOperDown = numISISInterfacesOperDown + value.get(api_vnet.constants.Y_NUMISISINTERFACESOPERDOWN, 0)

    oper_state = EdaUtils.calculate_operational_state(total_num_states=total_states, num_up_states=num_oper_up_states,
                                                      num_down_states=num_oper_down_states, num_unknown_states=num_oper_unknown_states)
    if oper_state == ENUM_OPER_STATE_DOWN:
        raise_virtual_network_down_alarm(cr_name=cr_obj.metadata.name, parent_alarms=parent_alarms,
                                         targets_affected=[{"name": target} for target in targets_affected])
    elif oper_state == ENUM_OPER_STATE_DEGRADED:
        raise_virtual_network_degraded_alarm(cr_name=cr_obj.metadata.name, parent_alarms=parent_alarms,
                                             targets_affected=[{"name": target} for target in targets_affected])
    last_change = calculate_last_change(cr_name=f'vnet-{cr_obj.metadata.name}', curr_oper_state=oper_state)

    status = {
        api_vnet.constants.Y_OPERATIONALSTATE: get_crd_compliant_oper_state(oper_state),
        api_vnet.constants.Y_LASTCHANGETIME: last_change,
        api_vnet.constants.Y_NUMSUBINTERFACES: agg_numSubInterfaces,
        api_vnet.constants.Y_NUMSUBINTERFACESOPERDOWN: agg_numSubInterfacesOperDown,
        api_vnet.constants.Y_NUMIRBINTERFACES: numIRBInterfaces,
        api_vnet.constants.Y_NUMIRBINTERFACESOPERDOWN: numIRBInterfacesOperDown,
        api_vnet.constants.Y_NUMROUTEDINTERFACES: numRoutedInterfaces,
        api_vnet.constants.Y_NUMROUTEDINTERFACESOPERDOWN: numRoutedInterfacesOperDown,
        api_vnet.constants.Y_NUMBGPPEERS: numBGPPeers,
        api_vnet.constants.Y_NUMBGPPEERSOPERDOWN: numBGPPeersOperDown,
        api_vnet.constants.Y_NUMOSPFINTERFACES: numOSPFInterfaces,
        api_vnet.constants.Y_NUMOSPFINTERFACESOPERDOWN: numOSPFInterfacesOperDown,
        api_vnet.constants.Y_NUMISISINTERFACES: numISISInterfaces,
        api_vnet.constants.Y_NUMISISINTERFACESOPERDOWN: numISISInterfacesOperDown,
        api_vnet.constants.Y_NODES: [x for x in nodes],
        api_vnet.constants.Y_NUMNODES: len(nodes)
    }

    eda.update_cr(
        schema=api_vnet.VIRTUALNETWORK_SCHEMA,
        name=cr_obj.metadata.name,
        status=status
    )


def raise_virtual_network_down_alarm(cr_name: str, parent_alarms: list[str], targets_affected: list):
    afunc.raise_virtual_network_down_alarm(
        name=f'{aconst.VIRTUAL_NETWORK_DOWN_TYPE}-{cr_name}',
        resource=cr_name,
        probable_cause='The VirtualNetwork will be "Down" when all associated BridgeDomains and Routers are down.',
        remedial_action='Verify the operational state and health of the VirtualNetwork.',
        parent_alarm=parent_alarms,
        targets_affected=targets_affected,
    )


def raise_virtual_network_degraded_alarm(cr_name: str, parent_alarms: list[str], targets_affected: list):
    afunc.raise_virtual_network_degraded_alarm(
        name=f'{aconst.VIRTUAL_NETWORK_DEGRADED_TYPE}-{cr_name}',
        resource=cr_name,
        probable_cause='The VirtualNetwork will be "Degraded" when some associated BridgeDomains and Routers are degraded or some but not all of them are down.',
        remedial_action='Verify the operational state and health of the VirtualNetwork.',
        parent_alarm=parent_alarms,
        targets_affected=targets_affected,
    )


def get_crd_compliant_oper_state(oper_state: str):
    if oper_state == ENUM_OPER_STATE_UP:
        return api_vnet.ENUM_VIRTUALNETWORKSTATUS_OPERATIONAL_STATE_UP
    elif oper_state == ENUM_OPER_STATE_DOWN:
        return api_vnet.ENUM_VIRTUALNETWORKSTATUS_OPERATIONAL_STATE_DOWN
    elif oper_state == ENUM_OPER_STATE_DEGRADED:
        return api_vnet.ENUM_VIRTUALNETWORKSTATUS_OPERATIONAL_STATE_DEGRADED
    elif oper_state == ENUM_OPER_STATE_UNKNOWN:
        return api_vnet.ENUM_VIRTUALNETWORKSTATUS_OPERATIONAL_STATE_UNKNOWN
