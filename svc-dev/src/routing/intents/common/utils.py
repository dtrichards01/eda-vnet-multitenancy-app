#!/usr/bin/env python3
import routing.alarms.pysrc.alarms as afunc


def is_only_spaces(s: str) -> bool:
    # Check if the string is None or consists of only spaces (or is empty)
    if s is None:  # pragma no cover
        return True
    return s.strip() == ''


def get_prefix_mask(ipaddr_with_mask: str):
    prefix = None
    mask = None
    parts = ipaddr_with_mask.split('/')
    if len(parts) == 2:
        prefix = parts[0]
        mask = parts[1]
    return prefix, mask


def raise_subinterfacedown_alarm(schema, resource_name: str, alarm_name: str,
                                 node_name: str, jspath: str, oper_down_reason: str,
                                 parent_alarms: list[str]):
    afunc.raise_subinterface_down_alarm(
        name=alarm_name,
        resource=resource_name,
        kind=schema.kind,
        probable_cause=f'The subinterface is operationally down: {oper_down_reason}',
        remedial_action='Verify the operational state and health of the subinterface.',
        jspath=jspath,
        parent_alarm=parent_alarms,
        targets_affected=[{"name": node_name}]
    )
