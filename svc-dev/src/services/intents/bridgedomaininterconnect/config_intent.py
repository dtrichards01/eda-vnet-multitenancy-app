#!/usr/bin/env python3
import eda_common as eda
import eda_config as ecfg
import utils.node_utils as nutils
import utils.exceptions as e
from common.constants import TAG_OS, KEY_SEPARATOR
from utils.log import log_msg
from services.intents.common.utils import EdaUtils
from services.intents.bridgedomaininterconnect.handlers import get_config_handler
from services.intents.bridgedomaininterconnect.init import init_globals_defaults, validate
from services.intents.common.imports import (
    bridgedomaininterconnect as api_bdintc,
    bridgedomaininterconnectstate as api_bdintcstate,
    bridgedomainstate as api_bdstate,
    bridgedomain as api_bd,
    constants as api_constants,
)

AUTO_ADMINISTRATOR = 'Auto'
AUTO_ASSIGNED_NUMBER = 'Auto'


def process_cr(cr):
    """Process BridgeDomainInterconnect CR."""
    log_msg("BridgeDomainInterconnect CR:", dict=cr)
    cr_obj = api_bdintc.BridgeDomainInterconnect.from_input(cr)
    if cr_obj is None:
        return

    validate(cr_obj)
    init_globals_defaults(cr_obj)

    bd_namespace = cr_obj.spec.bridge_domain_ref.namespace if cr_obj.spec.bridge_domain_ref.namespace else cr_obj.metadata.namespace

    bd_cr = ecfg.get_cr(
        schema=api_bd.BRIDGEDOMAIN_SCHEMA,
        name=cr_obj.spec.bridge_domain_ref.name,
        ns=bd_namespace
    )
    if not bd_cr:
        raise e.MissingDependency('BridgeDomain', cr_obj.spec.bridge_domain_ref.name)
    bd_cr_obj = api_bd.BridgeDomain.from_input(bd_cr)

    bd_state_cr = ecfg.get_cr(
        schema=api_bdstate.BRIDGEDOMAINSTATE_SCHEMA,
        name=cr_obj.spec.bridge_domain_ref.name,
        ns=bd_namespace
    )
    if not bd_state_cr:
        raise e.MissingDependency('BridgeDomainState', cr_obj.spec.bridge_domain_ref.name)

    bd_state_obj = api_bdstate.BridgeDomainState.from_input(bd_state_cr)

    target_nodes = {}

    if cr_obj.spec.node_selectors and len(cr_obj.spec.node_selectors) > 0:
        for node_cr in nutils.list_nodes(filter=[], label_filter=cr_obj.spec.node_selectors):
            target_nodes[node_cr[api_constants.Y_METADATA][api_bdintc.constants.Y_NAME]] = node_cr

    for node_name in (cr_obj.spec.nodes or []):
        node_cr = nutils.get_node(name=node_name)
        if node_cr is None:
            raise e.MissingDependency('Node', node_name)
        target_nodes[node_name] = node_cr

    interconnect_allocations = _allocate_interconnect_resources(
        cr_obj, target_nodes, bd_state_obj.spec.evi)

    processed_nodes: list[api_bdintcstate.InterconnectStateNode] = []
    for node_name, node_cr in target_nodes.items():
        config_handler = get_config_handler(node_cr[api_constants.Y_SPEC].get(TAG_OS))
        if config_handler:
            config_handler.handle_cr(cr_obj, node_cr, bd_cr_obj, bd_state_obj, interconnect_allocations)
            if cr_obj.spec.interconnect_bgp_instance.import_policy:
                EdaUtils.create_rtr_policy_deployment(policy_name=cr_obj.spec.interconnect_bgp_instance.import_policy, node_name=node_name)
            if cr_obj.spec.interconnect_bgp_instance.export_policy:
                EdaUtils.create_rtr_policy_deployment(policy_name=cr_obj.spec.interconnect_bgp_instance.export_policy, node_name=node_name)
            processed_nodes.append(api_bdintcstate.InterconnectStateNode(
                name=node_name,
                operating_system=node_cr[api_constants.Y_SPEC].get(TAG_OS)
            ))
        else:
            log_msg(f"BridgeDomainInterconnect is not supported for OS: {node_cr['spec'].get(TAG_OS)}")

    intc_state_spec = api_bdintcstate.BridgeDomainInterconnectStateSpec(
        bridge_domain_ref=cr_obj.spec.bridge_domain_ref,
        nodes=processed_nodes
    )
    eda.update_cr(
        schema=api_bdintcstate.BRIDGEDOMAININTERCONNECTSTATE_SCHEMA,
        name=cr_obj.metadata.name,
        ns=cr_obj.metadata.namespace,
        spec=intc_state_spec.to_input(),
        labels=cr_obj.metadata.labels
    )


def _get_first_node_system_ip(target_nodes: dict) -> str:
    if not target_nodes:
        raise e.InvalidInput("No nodes selected to resolve auto route distinguisher administrator")

    first_node_name = min(target_nodes)
    administrator = EdaUtils.get_system_if_ipv4_address(node_name=first_node_name)
    if not administrator:
        raise e.InvalidInput(
            f"No IPv4 address found for system interface on node {first_node_name}")

    return administrator


def _allocate_interconnect_resources(
        cr_obj: api_bdintc.BridgeDomainInterconnect,
        target_nodes: dict,
        primary_evi: int) -> dict:
    """Allocate resources for the interconnect BGP instance."""
    alloc_key = EdaUtils.get_interconnect_allocation_key(
        prefix="bdintc",
        name=cr_obj.spec.bridge_domain_ref.name,
        namespace=cr_obj.spec.bridge_domain_ref.namespace if cr_obj.spec.bridge_domain_ref.namespace else cr_obj.metadata.namespace
    )
    interconnect_bgp_instance = cr_obj.spec.interconnect_bgp_instance
    allocations = _allocate_route_distinguisher_resources(
        interconnect_bgp_instance,
        cr_obj.spec.primary_bgp_instance,
        target_nodes,
        alloc_key,
        primary_evi)

    if cr_obj.spec.interconnect_bgp_instance.evi is not None:
        allocations[api_bdstate.constants.Y_EVI] = cr_obj.spec.interconnect_bgp_instance.evi

    if cr_obj.spec.interconnect_bgp_instance.encapsulation == api_bdintc.ENUM_BRIDGEDOMAININTERCONNECTBGPSERVICEINSTANCE_ENCAPSULATION_VXLAN:
        tunnel_index = EdaUtils.get_tunnel_index(tunnel_index_pool=cr_obj.spec.interconnect_bgp_instance.vxlan.tunnel_index_pool, alloc_key=alloc_key)
        allocations[api_bdstate.constants.Y_TUNNELINDEX] = tunnel_index
        allocations[api_bdstate.constants.Y_VNI] = cr_obj.spec.interconnect_bgp_instance.vxlan.vni

    return allocations


def _allocate_route_distinguisher_resources(
        interconnect_bgp_instance,
        primary_bgp_instance,
        target_nodes: dict,
        alloc_key: str,
        primary_evi: int) -> dict:
    allocations = {}
    interconnect_route_distinguisher = _resolve_route_distinguisher(
        interconnect_bgp_instance.route_distinguisher,
        f"{alloc_key}{KEY_SEPARATOR}interconnect-rd",
        target_nodes,
        interconnect_bgp_instance.evi)
    if interconnect_route_distinguisher is not None:
        allocations[api_bdintc.constants.Y_INTERCONNECTBGPINSTANCE] = {
            api_bdintc.constants.Y_ROUTEDISTINGUISHER: interconnect_route_distinguisher
        }

    if primary_bgp_instance is not None:
        primary_route_distinguisher = _resolve_route_distinguisher(
            primary_bgp_instance.route_distinguisher,
            f"{alloc_key}{KEY_SEPARATOR}primary-rd",
            target_nodes,
            primary_evi)
        if primary_route_distinguisher is not None:
            allocations[api_bdintc.constants.Y_PRIMARYBGPINSTANCE] = {
                api_bdintc.constants.Y_ROUTEDISTINGUISHER: primary_route_distinguisher
            }

    return allocations


def _resolve_route_distinguisher(
        route_distinguisher,
        alloc_key: str,
        target_nodes: dict,
        auto_assigned_number: int | None):
    if route_distinguisher is None:
        return None

    administrator = route_distinguisher.administrator
    if administrator == AUTO_ADMINISTRATOR:
        administrator = _get_first_node_system_ip(target_nodes)

    assigned_number = route_distinguisher.assigned_number
    assigned_number_pool = route_distinguisher.assigned_number_pool
    if assigned_number_pool:
        pool = ecfg.Pool(
            name=assigned_number_pool,
            scope=administrator,
            type=ecfg.Pool.TYPE_INDEX)
        assigned_number = str(pool.alloc(alloc_key))
    elif assigned_number == AUTO_ASSIGNED_NUMBER:
        assigned_number = str(auto_assigned_number)

    return api_bdintc.BDIRouteDistinguisher(
        administrator=administrator,
        assigned_number=assigned_number,
        assigned_number_pool=assigned_number_pool)
