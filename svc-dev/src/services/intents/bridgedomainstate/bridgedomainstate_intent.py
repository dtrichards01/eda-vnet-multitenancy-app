#!/usr/bin/env python3
# script to handle BridgeDomainState cr
import eda_common as eda
import eda_state as estate
import utils.paths2 as path_utils2
from services.intents.common.utils import (
    TAG_OPER_STATE,
    ENUM_OPER_STATE_UP,
    ENUM_OPER_STATE_DOWN,
    ENUM_OPER_STATE_DEGRADED,
    ENUM_OPER_STATE_UNKNOWN,
    EdaUtils,
    AlarmUtils
)
from common.alarm_constants import BRIDGE_DOMAIN_DOWN, BRIDGE_DOMAIN_DEGRADED
from utils.log import log_msg
from services.intents.bridgedomainstate.handlers import get_state_handler
from services.intents.bridgedomainstate.common import get_bridge_domain_member_down_alarm_name
import services.alarms.pysrc.alarms as afunc
from utils.timestamp import calculate_last_change
from services.intents.common.imports import (
    bridgedomain as api_bridgedomain,
    bridgedomainstate as bdstate,
    virtualnetwork as api_vnet,
    vlanstate as api_vlanstate,
)


def process_state_cr(cr):
    log_msg('BridgeDomainState CR:', dict=cr)
    cr_obj = bdstate.BridgeDomainState.from_input(cr)
    bd_name = cr_obj.metadata.name
    num_bd_oper_down = 0
    num_bd_oper_up = 0
    num_bd_oper_unknown = 0
    total_bd_states = 0
    status = cr_obj.spec.to_input() if cr_obj.spec else {}
    status.pop(bdstate.constants.Y_CONFIGUREDNAME)
    nodes_names = []
    try:
        bd_nodes = estate.list_db(
            path=f'.apps.bridgedomain{{.name=="{bd_name}"}}.node',
            fields=[
                '**'
            ]
        )
    except:  # noqa  # pragma: no cover
        print(f'**exception during getting nodes for BridgeDomain {bd_name}')
        bd_nodes = None

    jspath = f'.apps.bridgedomain{{.name=="{bd_name}"}}'
    vlan_states = None
    try:
        vlan_states = estate.list_db(
            path=f'{jspath}.vlan',
            fields=[
                '**'
            ]
        )
    except:  # noqa  # pragma: no cover
        print(f'**exception during getting vlanstates for bridgedomain {bd_name}')

    bif_states = None
    try:
        bif_states = estate.list_db(
            path=f'{jspath}.bridgeinterface',
            fields=[
                '**'
            ]
        )
    except:  # noqa  # pragma: no cover
        print(f'**exception during getting bridgeInterface for bridgedomain {bd_name}')

    bd_vlans_ids = {}
    parent_alarms = []
    targets_affected = set()
    vlan_oper_state = calculate_dependency_oper_state(dependency_states=vlan_states, node_names=nodes_names, status=status,
                                                      bd_vlans_ids=bd_vlans_ids, parent_alarms=parent_alarms, targets_affected=targets_affected)
    bif_oper_state = calculate_dependency_oper_state(dependency_states=bif_states, node_names=nodes_names, status=status,
                                                     bd_vlans_ids=bd_vlans_ids, parent_alarms=parent_alarms, targets_affected=targets_affected)

    if bd_nodes:
        for bd_node in bd_nodes:
            path = bd_node.get('path')
            val = bd_node.get('value')
            parser = path_utils2.JPathParser(path)
            node_name = parser.get_last_value()  # last key is node name
            vlan_ids = list(bd_vlans_ids.get(node_name, set()))
            state_handler = get_state_handler(val['operatingSystem'])
            node_ns = val.get('nodeNamespace')
            if node_ns:
                bd_state_obj = state_handler.handle_cr(cr_obj=cr_obj, node=node_name, vlan_ids=vlan_ids, ns=node_ns)
            else:
                bd_state_obj = state_handler.handle_cr(cr_obj=cr_obj, node=node_name, vlan_ids=vlan_ids)
            nodes_names.append(node_name)
            if bd_state_obj.network_instance_state.oper_state == ENUM_OPER_STATE_DOWN:
                num_bd_oper_down += 1
                process_bridge_domain_member_down(cr_name=cr_obj.metadata.name,
                                                  node_name=node_name,
                                                  jspath=bd_state_obj.network_instance_state.jspath,
                                                  member_down_reason=bd_state_obj.network_instance_state.oper_down_reason,
                                                  parent_alarms=parent_alarms)
            elif bd_state_obj.network_instance_state.oper_state == ENUM_OPER_STATE_UP:
                num_bd_oper_up += 1
            elif bd_state_obj.network_instance_state.oper_state == ENUM_OPER_STATE_UNKNOWN:
                num_bd_oper_unknown += 1
            total_bd_states += 1
            if bd_state_obj.vxlan_intf_state and bd_state_obj.vxlan_intf_state.oper_state == ENUM_OPER_STATE_DOWN:
                AlarmUtils.raise_vxlan_intf_down_alarm(schema=api_bridgedomain.BRIDGEDOMAIN_SCHEMA,
                                                       cr_name=cr_obj.metadata.name,
                                                       node_name=node_name,
                                                       vxlan_intf_down_reason=bd_state_obj.vxlan_intf_state.oper_down_reason,
                                                       jspath=bd_state_obj.vxlan_intf_state.jspath,
                                                       parent_alarms=bd_state_obj.vxlan_intf_state.parent_alarms)

    bd_netinst_oper_state = EdaUtils.calculate_operational_state(total_num_states=total_bd_states, num_up_states=num_bd_oper_up,
                                                                 num_down_states=num_bd_oper_down, num_unknown_states=num_bd_oper_unknown)
    nodes = set(nodes_names)
    status[api_bridgedomain.constants.Y_NODES] = [x for x in nodes]
    status[api_bridgedomain.constants.Y_NUMNODES] = len(nodes)

    oper_state = calculate_bd_oper_state(bd_netinst_oper_state=bd_netinst_oper_state, vlan_oper_state=vlan_oper_state, bif_oper_state=bif_oper_state)
    bd_alarm_name = None
    if oper_state == ENUM_OPER_STATE_DOWN:
        bd_alarm_name = f'{BRIDGE_DOMAIN_DOWN}-{cr_obj.metadata.name}'
        raise_bd_down_alarm(alarm_name=bd_alarm_name, cr_name=cr_obj.metadata.name, parent_alarms=parent_alarms,
                            targets_affected=[{"name": target} for target in targets_affected])
    elif oper_state == ENUM_OPER_STATE_DEGRADED:
        bd_alarm_name = f'{BRIDGE_DOMAIN_DEGRADED}-{cr_obj.metadata.name}'
        raise_bd_degraded_alarm(alarm_name=bd_alarm_name, cr_name=cr_obj.metadata.name, parent_alarms=parent_alarms,
                                targets_affected=[{"name": target} for target in targets_affected])
    last_change = calculate_last_change(cr_name=f'bd-{cr_obj.metadata.name}', curr_oper_state=oper_state)

    status[api_bridgedomain.constants.Y_OPERATIONALSTATE] = get_crd_compliant_bd_oper_state(oper_state)
    status[api_bridgedomain.constants.Y_LASTCHANGETIME] = last_change

    db_status = {
        api_vnet.constants.Y_OPERATIONALSTATE: oper_state,
        api_vnet.constants.Y_NUMSUBINTERFACES: status[api_bridgedomain.constants.Y_NUMSUBINTERFACES],
        api_vnet.constants.Y_NUMSUBINTERFACESOPERDOWN: status[api_bridgedomain.constants.Y_NUMSUBINTERFACESOPERDOWN],
        api_vnet.constants.Y_NODES: status[api_bridgedomain.constants.Y_NODES],
        'alarmName': bd_alarm_name,
        'targetsAffected': list(targets_affected)
    }
    estate.update_db(path=f'.apps.bridgedomain{{.name=="{cr_obj.metadata.name}"}}.status',
                     value=db_status)
    eda.update_cr(
        schema=api_bridgedomain.BRIDGEDOMAIN_SCHEMA,
        name=cr_obj.metadata.name,
        status=status
    )


def get_crd_compliant_bd_oper_state(oper_state: str):
    if oper_state == ENUM_OPER_STATE_UP:
        return api_bridgedomain.ENUM_BRIDGEDOMAINSTATUS_OPERATIONAL_STATE_UP
    elif oper_state == ENUM_OPER_STATE_DOWN:
        return api_bridgedomain.ENUM_BRIDGEDOMAINSTATUS_OPERATIONAL_STATE_DOWN
    elif oper_state == ENUM_OPER_STATE_DEGRADED:
        return api_bridgedomain.ENUM_BRIDGEDOMAINSTATUS_OPERATIONAL_STATE_DEGRADED
    elif oper_state == ENUM_OPER_STATE_UNKNOWN:
        return api_bridgedomain.ENUM_BRIDGEDOMAINSTATUS_OPERATIONAL_STATE_UNKNOWN


def calculate_bd_oper_state(bd_netinst_oper_state: str, vlan_oper_state: str, bif_oper_state: str):
    intf_oper_states = [oper_state for oper_state in (vlan_oper_state, bif_oper_state) if oper_state is not None]
    all_oper_states = intf_oper_states + [bd_netinst_oper_state]
    if any(oper_state == ENUM_OPER_STATE_UNKNOWN for oper_state in all_oper_states):
        return ENUM_OPER_STATE_UNKNOWN
    if bd_netinst_oper_state == ENUM_OPER_STATE_DOWN or all(oper_state == ENUM_OPER_STATE_DOWN for oper_state in intf_oper_states):
        return ENUM_OPER_STATE_DOWN
    if all(oper_state == ENUM_OPER_STATE_UP for oper_state in all_oper_states):
        return ENUM_OPER_STATE_UP
    return ENUM_OPER_STATE_DEGRADED


def calculate_dependency_oper_state(dependency_states, node_names: list[str], status, bd_vlans_ids: dict,
                                    parent_alarms: list[str], targets_affected: set):
    num_dep_down = 0
    num_dep_up = 0
    num_dep_unknown = 0
    num_dep_states = 0
    total_num_subintf = 0
    total_num_subintf_oper_down = 0
    if dependency_states is not None:
        for dependency_state in dependency_states:
            value = dependency_state['value']
            total_num_subintf += value.get(api_vnet.constants.Y_NUMSUBINTERFACES, 0)
            total_num_subintf_oper_down += value.get(api_vnet.constants.Y_NUMSUBINTERFACESOPERDOWN, 0)
            if value.get('alarmName'):
                parent_alarms.append(value.get('alarmName'))
            if value.get('targetsAffected'):
                targets_affected.update(value.get('targetsAffected'))
            vlan_nodes = value.get('nodes', [])
            node_names.extend(vlan_nodes)
            oper_state = value.get(TAG_OPER_STATE)
            if oper_state == ENUM_OPER_STATE_DOWN:
                num_dep_down += 1
            elif oper_state == ENUM_OPER_STATE_UNKNOWN:
                num_dep_unknown += 1
            elif oper_state == ENUM_OPER_STATE_UP:
                num_dep_up += 1
            num_dep_states += 1
            vlan_id = value.get(api_vlanstate.constants.Y_VLANID, None)
            if vlan_id is not None:
                for n in vlan_nodes:
                    v_ids = bd_vlans_ids.setdefault(n, set())
                    v_ids.add(vlan_id)
        status[api_vnet.constants.Y_NUMSUBINTERFACES] = status.get(api_vnet.constants.Y_NUMSUBINTERFACES, 0) + total_num_subintf
        status[api_vnet.constants.Y_NUMSUBINTERFACESOPERDOWN] = status.get(api_vnet.constants.Y_NUMSUBINTERFACESOPERDOWN, 0) + total_num_subintf_oper_down
    if num_dep_states == 0:
        return None
    return EdaUtils.calculate_operational_state(total_num_states=num_dep_states, num_up_states=num_dep_up, num_down_states=num_dep_down, num_unknown_states=num_dep_unknown)


def process_bridge_domain_member_down(cr_name: str, node_name: str, jspath: str, member_down_reason: str, parent_alarms: list[str]):
    bd_member_down_alarm_name = raise_bridge_domain_member_down_alarm(cr_name=cr_name, node_name=node_name,
                                                                      jspath=jspath, member_down_reason=member_down_reason)
    if bd_member_down_alarm_name is not None:
        parent_alarms.append(bd_member_down_alarm_name)
        bd_member_path = f'.apps.bridgedomain{{.name=="{cr_name}"}}.memberalarm{{.nodename=="{node_name}"}}'
        estate.update_db(path=f'{bd_member_path}', value={
            "alarmName": bd_member_down_alarm_name,
        })


def raise_bridge_domain_member_down_alarm(cr_name: str, node_name: str, jspath: str, member_down_reason: str) -> str:
    bd_member_down_alarm_name = get_bridge_domain_member_down_alarm_name(cr_name=cr_name, node_name=node_name)
    probable_cause = " ".join([f'A BridgeDomain member will be "{ENUM_OPER_STATE_DOWN}" when the network-instance ',
                               'on the concerned node is operationally down'])
    if member_down_reason:
        probable_cause += f': {member_down_reason}'
    afunc.raise_bridge_domain_member_down_alarm(
        name=bd_member_down_alarm_name,
        resource=cr_name,
        probable_cause=probable_cause,
        remedial_action='Verify the operational state and health of the associated network-instance.',
        jspath=jspath,
        targets_affected=[{"name": node_name}],
    )
    return bd_member_down_alarm_name


def raise_bd_down_alarm(alarm_name: str, cr_name: str, parent_alarms: list[str], targets_affected: list):
    afunc.raise_bridge_domain_down_alarm(
        name=alarm_name,
        resource=cr_name,
        probable_cause=" ".join([f'The BridgeDomain will be "{ENUM_OPER_STATE_DOWN}" when network-instances on all associated nodes are down or ',
                                 'all attached VLANs and BridgeInterfaces are down']),
        remedial_action='Verify the operational state and health of the associated network-instance and attached VLANs and BridgeInterfaces.',
        parent_alarm=parent_alarms,
        targets_affected=targets_affected,
    )


def raise_bd_degraded_alarm(alarm_name: str, cr_name: str, parent_alarms: list[str], targets_affected: list):
    afunc.raise_bridge_domain_degraded_alarm(
        name=alarm_name,
        resource=cr_name,
        probable_cause=" ".join([f'The BridgeDomain will be "{ENUM_OPER_STATE_DEGRADED}" when network-instances on some associated nodes are down or ',
                                 'some attached VLANs, BridgeInterfaces are down']),
        remedial_action='Verify the operational state and health of the associated network-instance and attached VLANs and BridgeInterfaces.',
        parent_alarm=parent_alarms,
        targets_affected=targets_affected,
    )
