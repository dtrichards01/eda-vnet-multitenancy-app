#!/usr/bin/env python3
# script to handle IRBInterface cr
import eda_config as ecfg
import eda_common as eda
import utils.exceptions as e
import utils.node_utils as nutils
from services.intents.irbinterface.handlers import get_config_handler
from services.intents.irbinterface.init import validate, init_globals_defaults
from services.intents.common.utils import EdaUtils, KEY_ALL_NODES, V4_ADDR_MAP, V6_ADDR_MAP, IRB_NODES
from utils.log import log_msg
from services.intents.common.imports import (
    irbinterface as api_irbintf,
    vlanstate as api_vlanstate,
    bridgeinterfacestate as api_bridgeintfstate,
    router as api_router,
    bridgedomain as api_bridgedomain,
    irbinterfacestate as api_irbintfstate,
)


def process_cr(cr):
    log_msg('IRBInterface CR:', dict=cr)
    cr_obj = api_irbintf.IRBInterface.from_input(cr)
    validate(cr_obj)
    init_globals_defaults(cr_obj)

    # get router
    router_cr = ecfg.get_cr(schema=api_router.ROUTER_SCHEMA, name=cr_obj.spec.router)
    if not router_cr:  # pragma: no cover
        raise e.MissingDependency('Router', cr_obj.spec.router)
    rtr_cr_obj = api_router.Router.from_input(router_cr)
    rtr_configured_name = rtr_cr_obj.spec.configured_name if rtr_cr_obj.spec.configured_name else cr_obj.spec.router

    # get bridgeDomain
    bd_cr = ecfg.get_cr(schema=api_bridgedomain.BRIDGEDOMAIN_SCHEMA, name=cr_obj.spec.bridge_domain)
    if not bd_cr:  # pragma: no cover
        raise e.MissingDependency('BridgeDomain', cr_obj.spec.bridge_domain)
    bd_cr_obj = api_bridgedomain.BridgeDomain.from_input(bd_cr)
    bd_configured_name = bd_cr_obj.spec.configured_name if bd_cr_obj.spec.configured_name else cr_obj.spec.bridge_domain
    bd_type = bd_cr_obj.spec.type

    router_nodes = set()
    bd_nodes = set()
    if rtr_cr_obj.spec.node_selectors:
        log_msg(f'nodeselector is configured on router: {cr_obj.spec.router}')
        for cr in nutils.list_nodes(filter=[], label_filter=rtr_cr_obj.spec.node_selectors):
            router_nodes.add(cr['metadata']['name'])

    selector = set()
    selector.add(f'spec.bridgeDomain={cr_obj.spec.bridge_domain}')
    for vlan_state_cr in ecfg.list_crs(schema=api_vlanstate.VLANSTATE_SCHEMA, filter=list(selector)):
        vlan_state_obj = api_vlanstate.VLANState.from_input(vlan_state_cr)
        if vlan_state_obj.spec.subinterfaces and len(vlan_state_obj.spec.subinterfaces) > 0:
            for sub_if in vlan_state_obj.spec.subinterfaces:
                if sub_if.node:
                    bd_nodes.add(sub_if.node)

    for bif_state_cr in ecfg.list_crs(schema=api_bridgeintfstate.BRIDGEINTERFACESTATE_SCHEMA, filter=list(selector)):
        bif_state_obj = api_bridgeintfstate.BridgeInterfaceState.from_input(bif_state_cr)
        if bif_state_obj.spec.subinterfaces and len(bif_state_obj.spec.subinterfaces) > 0:
            for sub_if in bif_state_obj.spec.subinterfaces:
                if sub_if.node:
                    bd_nodes.add(sub_if.node)

    # get ingress and egress references
    ingress_ref_map, egress_ref_map = EdaUtils.get_aclqos_references(ingress=cr_obj.spec.ingress, egress=cr_obj.spec.egress)
    irb_addr_info = EdaUtils.get_irb_addresses(irb_if_obj=cr_obj)
    ipv4_addr_map = irb_addr_info.get(V4_ADDR_MAP)
    ipv6_addr_map = irb_addr_info.get(V6_ADDR_MAP)
    irb_nodes = irb_addr_info.get(IRB_NODES)
    additional_bd_nodes = set()
    nodes = set()
    # calculate nodes for irb/router deployments
    if rtr_cr_obj.spec.node_selectors:
        # check if irb nodes are subset of nodeselector
        nodes.update(router_nodes)
        for node_name in irb_nodes:
            if node_name not in router_nodes:
                log_msg(f'warning: skipping irb/router deployment on node [{node_name}] as its not selected by router [{cr_obj.spec.router}] nodeselector')
        # we also need bridgedomain deployment on those nodes where bridgedomain is not deployed
        additional_bd_nodes = router_nodes.difference(bd_nodes)

    else:
        # deploy irb on all the nodes where bridgedomain is deployed and additional nodes in irb.
        nodes.update(bd_nodes)
        for node_name in irb_nodes:
            if node_name not in bd_nodes:
                nodes.add(node_name)
                additional_bd_nodes.add(node_name)

    node_irb_interface = []
    com_ipv4_addr = ipv4_addr_map.get(KEY_ALL_NODES)
    com_ipv6_addr = ipv6_addr_map.get(KEY_ALL_NODES)

    for node_name in nodes:
        node_cr = nutils.get_node(name=node_name)
        if node_cr is not None:
            EdaUtils.create_ingress_egress_deployments(ingress_ref_map=ingress_ref_map,
                                                       egress_ref_map=egress_ref_map,
                                                       node_name=node_name)
            EdaUtils.create_router_deployment(router_name=cr_obj.spec.router,
                                              node_name=node_name)
            # list comprehension.
            # create new list from com_ipv4_addr and any node specific address list ex: ipv4_addr_map.get(node_name, [])

            v4_addrs = [item for sublist in [ipv4_addr_map.get(node_name, []), com_ipv4_addr] for item in sublist]
            v6_addrs = [item for sublist in [ipv6_addr_map.get(node_name, []), com_ipv6_addr] for item in sublist]

            config_handler = get_config_handler(node_cr=node_cr)
            irb_info = config_handler.handle_cr(cr_obj=cr_obj,
                                                node_cr=node_cr,
                                                ingress_ref_map=ingress_ref_map,
                                                egress_ref_map=egress_ref_map,
                                                v4_addrs=v4_addrs,
                                                v6_addrs=v6_addrs,
                                                bd_configured_name=bd_configured_name,
                                                rtr_configured_name=rtr_configured_name,
                                                bd_type=bd_type)
            node_irb_interface.append(irb_info)

    # create bridgedomain deployment for additional_bd_nodes
    for node_name in additional_bd_nodes:
        EdaUtils.create_bridgedomain_deployment(bridgeDomain=cr_obj.spec.bridge_domain, node_name=node_name)

    irb_intf_state_spec = {
        api_irbintfstate.constants.Y_ROUTER: cr_obj.spec.router,
        api_irbintfstate.constants.Y_ROUTERCONFIGUREDNAME: rtr_configured_name,
        api_irbintfstate.constants.Y_BRIDGEDOMAIN: cr_obj.spec.bridge_domain,
        api_irbintfstate.constants.Y_BRIDGEDOMAINCONFIGUREDNAME: bd_configured_name,
        api_irbintfstate.constants.Y_INTERFACES: node_irb_interface
    }
    if cr_obj.spec.bfd is not None and cr_obj.spec.bfd.enabled is True:
        irb_intf_state_spec[api_irbintfstate.constants.Y_BFDENABLED] = True
    # create IRBInterface state CR.
    eda.update_cr(
        schema=api_irbintfstate.IRBINTERFACESTATE_SCHEMA,
        name=cr_obj.metadata.name,
        spec=irb_intf_state_spec,
        labels=cr_obj.metadata.labels)
