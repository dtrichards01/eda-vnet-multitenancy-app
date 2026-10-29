import os
# from interfaces.api.v1alpha1.pysrc.interfacestate import InterfaceState
# from interfaces.api.v1alpha1.pysrc.interfacestate import ENUM_INTERFACESTATESPECROLE_LOOPBACK
import eda_config as ecfg
import eda_state as estate
from common.constants import LOOPBACK_ID_POOL, SCOPE_GLOBAL
from utils.log import log_msg
# from common.metadata import Y_METADATA, Y_NAME
from common.alarm_constants import INTF_MEMBER_DOWN, INTF_DOWN, INTF_DEGRADED
from interfaces.intents.common.imports import (
    interfacestate as api_intfstate,
    interface as api_intf,
    Y_METADATA,
    Y_NAME,
)

EDA_TOPOLINK_ANNOTATION = 'eda.nokia.com/topolink'

MULTIHOMING_MODE_VALUE = {
    api_intf.ENUM_MULTIHOMING_MODE_ALLACTIVE: 'all-active',
    api_intf.ENUM_MULTIHOMING_MODE_SINGLEACTIVE: 'single-active',
    api_intf.ENUM_MULTIHOMING_MODE_PORTACTIVE: 'port-active',
}

STANDBY_SIGNALING_VALUE = {
    api_intf.ENUM_ETHERNET_STANDBY_SIGNALING_LACP: 'lacp',
    api_intf.ENUM_ETHERNET_STANDBY_SIGNALING_POWEROFF: 'power-off',
}


def get_multihoming_mode(mode: str) -> str:
    return MULTIHOMING_MODE_VALUE.get(mode, mode)


def get_standby_signaling(standby_signaling: str) -> str:
    return STANDBY_SIGNALING_VALUE.get(standby_signaling, standby_signaling)


class MemberAttributes:
    def __init__(
            self,
            node: str,
            interface: str,
            operational_state: str,
            jspath: str,
            enabled: bool,
            oper_down_reason: str | None=None):
        self.node = node
        self.interface = interface
        self.operational_state = operational_state
        self.jspath = jspath
        self.enabled = enabled
        self.oper_down_reason = oper_down_reason


class InterfaceAttributes:
    def __init__(
            self,
            name: str,
            enabled: bool,
            members: list[MemberAttributes]):
        self.name = name
        self.enabled = enabled
        self.members = members


class AlarmAttributes:
    def __init__(
            self,
            name: str,
            type: str,
            jspath: str,
            parent_alarms: list[str],
            targets_affected: list):
        self.name = name
        self.type = type
        self.jspath = jspath
        self.parent_alarms = parent_alarms
        self.targets_affected = targets_affected


def get_intf_mem_down_alarm_name(node_name: str, intf_resource: str, intf_member_name: str) -> str | None:
    intf_mem_down_alarm_name = f'{INTF_MEMBER_DOWN}-{intf_resource}-{node_name}-{intf_member_name}'
    intf_mem_down_alarm = estate.get_db(path=f'.alarms.v1.current-alarm{{.name=="{intf_mem_down_alarm_name}"}}', fields=['**'])
    if intf_mem_down_alarm:
        return intf_mem_down_alarm_name

def get_intf_down_alarm_name(intf_resource: str) -> str | None:
    """Return the InterfaceDown alarm name for intf_resource if it exists in the alarm DB."""
    alarm_name = f'{INTF_DOWN}-{intf_resource}'
    try:
        if estate.get_db(path=f'.alarms.v1.current-alarm{{.name=="{alarm_name}"}}', fields=['**']):
            return alarm_name
    except (TypeError, ValueError):
        pass
    return None

def get_intf_degraded_alarm_name(intf_resource: str) -> str | None:
    """Return the InterfaceDegraded alarm name for intf_resource if it exists in the alarm DB."""
    alarm_name = f'{INTF_DEGRADED}-{intf_resource}'
    try:
        if estate.get_db(path=f'.alarms.v1.current-alarm{{.name=="{alarm_name}"}}', fields=['**']):
            return alarm_name
    except (TypeError, ValueError):
        pass
    return None

def get_perceived_oper_state(intf_resource: str, member: MemberAttributes) -> str:
    log_msg(f'Interface resource: {intf_resource} node: {member.node} member: {member.interface} oper_down_reason: {member.oper_down_reason}')
    if member.operational_state == api_intf.ENUM_MEMBERSTATUS_OPERATIONAL_STATE_DOWN and member.oper_down_reason == api_intf.ENUM_MEMBERSTATUS_OPERATIONAL_STATE_REASON_STANDBY:
        return api_intf.ENUM_MEMBERSTATUS_OPERATIONAL_STATE_UP
    return member.operational_state

def get_intf_mem_down_alarm_attrs(intf_name: str, is_intf_enabled: bool, member: MemberAttributes) -> AlarmAttributes:
    if member.enabled and is_intf_enabled:
        return AlarmAttributes(
            name=f'{INTF_MEMBER_DOWN}-{intf_name}-{member.node}-{member.interface}',
            type=INTF_MEMBER_DOWN,
            jspath=member.jspath,
            parent_alarms=[],
            targets_affected=[{"name": member.node}]
        )

def get_interface_alarms(intf_attr: InterfaceAttributes) -> tuple[AlarmAttributes, list[AlarmAttributes]]:
    at_least_one_member_enabled = False
    at_least_one_member_oper_up = False
    intf_member_down_alarms = []
    intf_down_alarm_attrs = None
    intf_parent_alarms = []
    intf_targets_affected = set()
    for member in intf_attr.members:
        if member.enabled and intf_attr.enabled:
            at_least_one_member_enabled = True
        perceived_oper_state = get_perceived_oper_state(intf_attr.name, member)
        intf_member_down_alarm = None
        if perceived_oper_state == api_intf.ENUM_MEMBERSTATUS_OPERATIONAL_STATE_UP:
            at_least_one_member_oper_up = True
        elif perceived_oper_state == api_intf.ENUM_MEMBERSTATUS_OPERATIONAL_STATE_DOWN:
            intf_member_down_alarm = get_intf_mem_down_alarm_attrs(intf_attr.name, intf_attr.enabled, member)
        if intf_member_down_alarm:
            intf_parent_alarms.append(intf_member_down_alarm.name)
            intf_member_down_alarms.append(intf_member_down_alarm)
            intf_targets_affected.add(intf_member_down_alarm.targets_affected[0]["name"])
    if not at_least_one_member_oper_up and at_least_one_member_enabled:
        intf_down_alarm_attrs = AlarmAttributes(
            name=f'{INTF_DOWN}-{intf_attr.name}',
            type=INTF_DOWN,
            jspath="",
            parent_alarms=intf_parent_alarms,
            targets_affected=[{"name": target} for target in intf_targets_affected]
        )
    elif len(intf_member_down_alarms) > 0:
        intf_down_alarm_attrs = AlarmAttributes(
            name=f'{INTF_DEGRADED}-{intf_attr.name}',
            type=INTF_DEGRADED,
            jspath="",
            parent_alarms=intf_parent_alarms,
            targets_affected=[{"name": target} for target in intf_targets_affected]
        )
    return intf_down_alarm_attrs, intf_member_down_alarms


def get_interface_info(if_state_cr):
    """Return (lag_ifs, node_if_map) by deserializing an InterfaceState CR once.

    Combines the work of get_lag_if_info and get_node_if_info into a single
    InterfaceState.from_input call to halve per-CR deserialization cost.
    """
    lag_ifs = []
    node_if_map = {}
    if_state_obj = api_intfstate.InterfaceState.from_input(if_state_cr)
    isLoopback = if_state_obj.spec.role == api_intfstate.ENUM_INTERFACESTATESPEC_ROLE_LOOPBACK
    node_names = {m.node for m in if_state_obj.spec.members}
    isMHLag = len(node_names) > 1
    if if_state_obj.spec.lag is not None:
        for member in if_state_obj.spec.members:
            if member.aggregate_id is not None:
                lag_ifs.append({
                    "interface": member.interface,
                    "nodeInterface": member.node_interface,
                    "interfaceResource": if_state_obj.metadata.name,
                    "node": member.node,
                })
    for member in if_state_obj.spec.members:
        if member.aggregate_id is not None:
            continue
        node_if_map.setdefault(member.node, {
            "interface": member.interface,
            "nodeInterface": member.node_interface,
            "interfaceResource": if_state_obj.metadata.name,
            "isLoopback": isLoopback,
            "isMHLag": isMHLag,
        })
    return lag_ifs, node_if_map


def get_node_if_info(if_state_cr):
    if_info = {}
    if_state_obj = api_intfstate.InterfaceState.from_input(if_state_cr)
    isLoopback = True if if_state_obj.spec.role == api_intfstate.ENUM_INTERFACESTATESPEC_ROLE_LOOPBACK else False
    node_names = {m.node for m in if_state_obj.spec.members}
    isMHLag = len(node_names) > 1
    for member in if_state_obj.spec.members:
        if member.aggregate_id is not None:
            continue  # aggregateId is only populated for members of the lag, so if interface is lag, then return node and interface name pair
        if_info.setdefault(member.node, {
            "interface": member.interface,
            "nodeInterface": member.node_interface,
            "interfaceResource": if_state_obj.metadata.name,
            "isLoopback": isLoopback,
            "isMHLag": isMHLag,
        })

    return if_info


def get_lag_if_info(if_state_cr):
    lag_ifs = []
    if_state_obj = api_intfstate.InterfaceState.from_input(if_state_cr)
    if if_state_obj.spec.lag is not None:
        for member in if_state_obj.spec.members:
            if member.aggregate_id is not None:
                lag_ifs.append({
                    "interface": member.interface,
                    "nodeInterface": member.node_interface,
                    "interfaceResource": if_state_obj.metadata.name,
                    "node": member.node
                })
    return lag_ifs


def get_loopback_if_info(interface_cr: api_intf.Interface, intf_name: str, node_cr: dict):
    parts = intf_name.split('-', 1)
    norm_if_name = intf_name
    if len(parts) != 2 or parts[0] != 'loopback' or not parts[1].isdigit():
        node_name = node_cr[Y_METADATA][Y_NAME]
        # allocate index from loopback pool
        loopback_pool_obj = ecfg.Pool(name=LOOPBACK_ID_POOL, scope=node_name, type=ecfg.Pool.TYPE_INDEX)
        loopback_id = loopback_pool_obj.alloc(intf_name)
        norm_if_name = f'loopback-{loopback_id}'

    if_cr_name = interface_cr.metadata.name
    desc = f'{if_cr_name}: {intf_name}'
    return norm_if_name, desc


def alloc_anycast_vtep_ip(interface_cr: api_intf.Interface) -> str | None:
    """Allocate (or retrieve) the anycast VTEP IPv4 address for a multi-homed LAG.

    Returns the allocated IP string when vtep.mode is Anycast, vtep.anycastIPv4Pool is
    set, and the interface members span more than one node (anycast requires at least
    two nodes to be meaningful). Returns None otherwise.

    The allocation key is a stable, sorted comma-joined list of all distinct member
    node names so that every intent execution for the same set of nodes resolves to
    the same address.
    """
    vtep = (
        interface_cr.spec.lag.multihoming.vtep
        if interface_cr.spec.lag
        and interface_cr.spec.lag.multihoming
        and interface_cr.spec.lag.multihoming.vtep
        else None
    )
    if not vtep or vtep.mode != api_intf.ENUM_VTEPMODE_ANYCAST or not vtep.anycast_ipv4_pool:
        return None
    distinct_nodes = sorted({m.node for m in interface_cr.spec.members})
    if len(distinct_nodes) < 2:
        return None
    node_set_key = ','.join(distinct_nodes)
    return ecfg.Pool(
        name=vtep.anycast_ipv4_pool, scope=SCOPE_GLOBAL, type=ecfg.Pool.TYPE_IP
    ).alloc(node_set_key)
