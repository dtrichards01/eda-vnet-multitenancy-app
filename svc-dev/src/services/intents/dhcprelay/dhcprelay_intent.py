#!/usr/bin/env python3
# script to handle DHCPRelay cr
import eda_config as ecfg
import utils.node_utils as nutils
from utils.log import log_msg
from services.intents.dhcprelay.init import validate
from services.intents.dhcprelay.handlers import get_config_handler

from services.intents.common.imports import (
    dhcprelay as api_dhcprelay,
    irbinterfacestate as api_irbintfstate,
    routedinterfacestate as api_routedintfstate,
)


def process_cr(cr):
    log_msg('DHCPRelay CR:', dict=cr)
    cr_obj = api_dhcprelay.DHCPRelay.from_input(cr)
    validate(cr_obj)
    # get irb interface.
    if cr_obj.spec.irb_interface_selectors:
        for irb_if_state in ecfg.list_crs(schema=api_irbintfstate.IRBINTERFACESTATE_SCHEMA, filter=[], label_filter=cr_obj.spec.irb_interface_selectors):
            irb_if_state_obj = api_irbintfstate.IRBInterfaceState.from_input(irb_if_state)
            for node_if in irb_if_state_obj.spec.interfaces:
                ip_addresses = get_primary_addresses(v4_addresses=node_if.ipv4_addresses, v6_addresses=node_if.ipv6_addresses)
                if_parts = node_if.node_interface.rsplit('.', 1)
                node_cr = nutils.get_node(name=node_if.node)
                config_handler = get_config_handler(node_cr)
                config_handler.handle_cr(cr_obj=cr_obj, node_name=node_if.node,
                                         node_interface=if_parts[0],
                                         subInterfaceIndex=int(if_parts[1]) if len(if_parts) > 1 else None,
                                         ip_addresses=ip_addresses,
                                         router_name=irb_if_state_obj.spec.router_configured_name,
                                         eda_if_name=irb_if_state_obj.metadata.name,
                                         if_type='irbif')

    if cr_obj.spec.routed_interface_selectors:
        for rtr_if_state in ecfg.list_crs(schema=api_routedintfstate.ROUTEDINTERFACESTATE_SCHEMA, filter=[], label_filter=cr_obj.spec.routed_interface_selectors):
            rtr_if_state_obj = api_routedintfstate.RoutedInterfaceState.from_input(rtr_if_state)
            ip_addresses = get_primary_addresses(v4_addresses=rtr_if_state_obj.spec.ipv4_addresses, v6_addresses=rtr_if_state_obj.spec.ipv6_addresses)
            for node_if in rtr_if_state_obj.spec.subinterfaces:
                node_cr = nutils.get_node(name=node_if.node)
                config_handler = get_config_handler(node_cr)
                config_handler.handle_cr(cr_obj=cr_obj, node_name=node_if.node,
                                         node_interface=node_if.node_interface,
                                         subInterfaceIndex=node_if.subinterface_index,
                                         ip_addresses=ip_addresses,
                                         router_name=rtr_if_state_obj.spec.router_configured_name,
                                         eda_if_name=rtr_if_state_obj.metadata.name,
                                         if_type='rtrif')


def get_primary_addresses(v4_addresses, v6_addresses):
    ip_addresses = []
    if v4_addresses:
        for addr in v4_addresses:
            if addr.primary and addr.primary is True:
                ip_addresses.append(addr.ip_prefix.split('/')[0])
                break
    if v6_addresses:
        for addr in v6_addresses:
            if addr.primary and addr.primary is True:
                ip_addresses.append(addr.ip_prefix.split('/')[0])
                break
    return ip_addresses
