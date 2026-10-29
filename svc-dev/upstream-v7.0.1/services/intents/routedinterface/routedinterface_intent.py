#!/usr/bin/env python3
# script to handle RoutedInterface cr
import eda_config as ecfg
import eda_common as eda
import utils.exceptions as e
import utils.node_utils as nutils
from services.intents.routedinterface.init import validate, init_globals_defaults
from services.intents.routedinterface.handlers import get_config_handler
from services.intents.common.utils import EdaUtils
from utils.log import log_msg
import interfaces.intents.common.utils as ifutils
from services.intents.common.imports import (
    routedinterface as api_routedintf,
    router as api_router,
    routedinterfacestate as api_routedintfstate,
    interfacestate as api_intfstate,
    Y_SPEC,
)


def process_cr(cr):
    log_msg('RoutedInterface CR:', dict=cr)
    cr_obj = api_routedintf.RoutedInterface.from_input(cr)
    validate(cr_obj)
    init_globals_defaults(cr_obj)
    if_cr = ecfg.get_cr(schema=api_intfstate.INTERFACESTATE_SCHEMA, name=cr_obj.spec.interface)
    if not if_cr:  # pragma: no cover
        raise e.MissingDependency(type='InterfaceState', name=cr_obj.spec.interface)

    # get router cr for configured name
    rtr_cr = ecfg.get_cr(schema=api_router.ROUTER_SCHEMA, name=cr_obj.spec.router)
    if not rtr_cr:  # pragma: no cover
        raise e.MissingDependency('Router', cr_obj.spec.router)
    rtr_cr_obj = api_router.Router.from_input(rtr_cr)
    configured_rtr_name = rtr_cr_obj.spec.configured_name if rtr_cr_obj.spec.configured_name else cr_obj.spec.router

    # get ingress and egress references
    ingress_ref_map, egress_ref_map = EdaUtils.get_aclqos_references(ingress=cr_obj.spec.ingress, egress=cr_obj.spec.egress)
    intf_list = []
    for node, if_info in ifutils.get_node_if_info(if_state_cr=if_cr).items():
        intf_info = _handle_router_intf_for_node(cr_obj=cr_obj,
                                                 configured_rtr_name=configured_rtr_name,
                                                 node_name=node,
                                                 if_info=if_info,
                                                 ingress_ref_map=ingress_ref_map,
                                                 egress_ref_map=egress_ref_map)
        if intf_info:
            intf_list.append(intf_info)

    state_spec = {
        api_routedintfstate.constants.Y_ROUTER: cr_obj.spec.router,
        api_routedintfstate.constants.Y_ROUTERCONFIGUREDNAME: configured_rtr_name,
        api_routedintfstate.constants.Y_SUBINTERFACES: intf_list,
    }
    if cr_obj.spec.bfd is not None and cr_obj.spec.bfd.enabled is True:
        state_spec[api_routedintfstate.constants.Y_BFDENABLED] = True
    if cr_obj.spec.ipv4_addresses and len(cr_obj.spec.ipv4_addresses) > 0:
        for addr in cr_obj.spec.ipv4_addresses:
            primary = False
            if addr.primary:
                primary = True
            # state_spec['ipv4Addresses'].append({'ipPrefix': addr.ipPrefix.lower(), 'primary': primary})
            state_spec.setdefault(api_routedintfstate.constants.Y_IPV4ADDRESSES, []).append({api_routedintf.constants.Y_IPPREFIX: addr.ip_prefix.lower(), api_routedintf.constants.Y_PRIMARY: primary})
        # state_spec['ipv4Addresses'] = [{'ipPrefix': addr.ipPrefix.lower(), 'primary': addr.primary if addr.primary is not None else False} for addr in cr_obj.spec.ipv4Addresses]
    if cr_obj.spec.ipv6_addresses and len(cr_obj.spec.ipv6_addresses) > 0:
        for addr in cr_obj.spec.ipv6_addresses:
            primary = False
            if addr.primary:
                primary = True
            state_spec.setdefault(api_routedintfstate.constants.Y_IPV6ADDRESSES, []).append({api_routedintf.constants.Y_IPPREFIX: addr.ip_prefix.lower(), api_routedintf.constants.Y_PRIMARY: primary})
        # state_spec['ipv6Addresses'] = [{'ipPrefix': addr.ipPrefix.lower(), 'primary': addr.primary if addr.primary is not None else False} for addr in cr_obj.spec.ipv6Addresses]

    # create RoutedInterface state CR.
    eda.update_cr(
        schema=api_routedintfstate.ROUTEDINTERFACESTATE_SCHEMA,
        name=cr_obj.metadata.name,
        spec=state_spec,
        labels=cr_obj.metadata.labels)

    if if_cr[Y_SPEC][api_intfstate.constants.Y_ROLE] != api_intfstate.ENUM_INTERFACESTATESPEC_ROLE_LOOPBACK:
        # create edge-interface for routed-interface
        EdaUtils.create_edge_interfaces(sub_interfaces=intf_list,
                                        if_obj=cr_obj,
                                        bridge_domain=None,
                                        cr_labels=cr_obj.metadata.labels)


def _handle_router_intf_for_node(cr_obj: api_routedintf.RoutedInterface, configured_rtr_name, node_name, if_info, ingress_ref_map, egress_ref_map):
    node_cr = nutils.get_node(name=node_name)
    if node_cr is not None:
        EdaUtils.create_ingress_egress_deployments(ingress_ref_map=ingress_ref_map,
                                                   egress_ref_map=egress_ref_map,
                                                   node_name=node_name)
        EdaUtils.create_router_deployment(router_name=cr_obj.spec.router,
                                          node_name=node_name)
        config_handler = get_config_handler(node_cr)
        intf_info = config_handler.handle_cr(cr_obj=cr_obj,
                                             configured_rtr_name=configured_rtr_name,
                                             node_cr=node_cr,
                                             if_info=if_info,
                                             ingress_ref_map=ingress_ref_map,
                                             egress_ref_map=egress_ref_map)
        return intf_info
