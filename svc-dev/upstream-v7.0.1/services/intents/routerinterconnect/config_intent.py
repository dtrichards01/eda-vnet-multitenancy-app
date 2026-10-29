#!/usr/bin/env python3
import eda_common as eda
import eda_config as ecfg
import utils.node_utils as nutils
import utils.exceptions as e
import utils.schema as s
from common.constants import TAG_OS, KEY_SEPARATOR, SCOPE_GLOBAL
from utils.log import log_msg
from services.intents.common.utils import EdaUtils
from services.intents.routerinterconnect.handlers import get_config_handler
from services.intents.routerinterconnect.init import init_globals_defaults, validate
from services.intents.common.imports import (
    routerinterconnect as api_rtrconnect,
    routerinterconnectstate as api_rtrintcstate,
    routerstate as api_rtrstate,
    router as api_router,
    constants as api_constants,
)


def process_cr(cr):
    """Process RouterInterconnect CR."""
    log_msg("RouterInterconnect CR:", dict=cr)
    cr_obj = api_rtrconnect.RouterInterconnect.from_input(cr)
    if cr_obj is None:
        return

    validate(cr_obj)
    init_globals_defaults(cr_obj)

    # Determine target namespace (could be different from RouterInterconnect's namespace)
    router_namespace = cr_obj.spec.router_ref.namespace if cr_obj.spec.router_ref.namespace else cr_obj.metadata.namespace

    # Fetch Router CR from target namespace (for configuration details)
    router_cr = ecfg.get_cr(
        schema=api_router.ROUTER_SCHEMA,
        name=cr_obj.spec.router_ref.name,
        ns=router_namespace
    )
    if not router_cr:
        raise e.MissingDependency('Router', cr_obj.spec.router_ref.name)
    rtr_cr_obj = api_router.Router.from_input(router_cr)

    # validate if router and interconnect are of type IPVPN
    if rtr_cr_obj.spec.type == api_router.ENUM_ROUTERSPEC_TYPE_IPVPN and cr_obj.spec.interconnect_bgp_instance.control_plane == api_rtrconnect.ENUM_ROUTERINTERCONNECTBGPSERVICEINSTANCE_CONTROL_PLANE_IPVPN:
        raise e.InvalidInput("Router and RouterInterconnect cannot be of type IPVPN")

    # Fetch RouterState CR from target namespace (for allocations)
    rtr_state_cr = ecfg.get_cr(
        schema=api_rtrstate.ROUTERSTATE_SCHEMA,
        name=cr_obj.spec.router_ref.name,
        ns=router_namespace
    )
    if not rtr_state_cr:
        raise e.MissingDependency('RouterState', cr_obj.spec.router_ref.name)

    rtr_state_obj = api_rtrstate.RouterState.from_input(rtr_state_cr)

    # Allocate resources for interconnect BGP instance (BGP instance 2)
    interconnect_allocations = {}
    if cr_obj.spec.interconnect_bgp_instance.control_plane == api_rtrconnect.ENUM_ROUTERINTERCONNECTBGPSERVICEINSTANCE_CONTROL_PLANE_EVPN:
        interconnect_allocations = _allocate_interconnect_resources(cr_obj)

    # Resolve target nodes
    target_nodes = {}

    if cr_obj.spec.node_selectors and len(cr_obj.spec.node_selectors) > 0:
        for node_cr in nutils.list_nodes(filter=[], label_filter=cr_obj.spec.node_selectors):
            target_nodes[node_cr[api_constants.Y_METADATA][api_rtrconnect.constants.Y_NAME]] = node_cr

    for node_name in (cr_obj.spec.nodes or []):
        node_cr = nutils.get_node(name=node_name)
        if node_cr is None:
            raise e.MissingDependency('Node', node_name)
        target_nodes[node_name] = node_cr

    # Process each target node
    processed_nodes: list[api_rtrintcstate.InterconnectStateNode] = []
    for node_name, node_cr in target_nodes.items():
        config_handler = get_config_handler(node_cr[api_constants.Y_SPEC].get(TAG_OS))
        if config_handler:
            # Pass Router CR, RouterState, and interconnect allocations to handler
            config_handler.handle_cr(cr_obj, node_cr, rtr_cr_obj, rtr_state_obj, interconnect_allocations)
            # create policy deployment crs
            if cr_obj.spec.interconnect_bgp_instance.import_policy:
                EdaUtils.create_rtr_policy_deployment(policy_name=cr_obj.spec.interconnect_bgp_instance.import_policy, node_name=node_name)
            if cr_obj.spec.interconnect_bgp_instance.export_policy:
                EdaUtils.create_rtr_policy_deployment(policy_name=cr_obj.spec.interconnect_bgp_instance.export_policy, node_name=node_name)
            processed_nodes.append(api_rtrintcstate.InterconnectStateNode(
                name=node_name,
                operating_system=node_cr[api_constants.Y_SPEC].get(TAG_OS)
            ))
        else:
            log_msg(f"RouterInterconnect is not supported for OS: {node_cr['spec'].get(TAG_OS)}")

    intc_state_spec = api_rtrintcstate.RouterInterconnectStateSpec(
        router_ref=cr_obj.spec.router_ref,
        nodes=processed_nodes
    )
    eda.update_cr(
        schema=api_rtrintcstate.ROUTERINTERCONNECTSTATE_SCHEMA,
        name=cr_obj.metadata.name,
        ns=cr_obj.metadata.namespace,
        spec=intc_state_spec.to_input(),
        labels=cr_obj.metadata.labels
    )


def _allocate_interconnect_resources(cr_obj: api_rtrconnect.RouterInterconnect) -> dict:
    """Allocate resources for the interconnect BGP instance."""
    alloc_key = EdaUtils.get_interconnect_allocation_key(prefix="rtrintc",
                                                         name=cr_obj.spec.router_ref.name,
                                                         namespace=cr_obj.spec.router_ref.namespace if cr_obj.spec.router_ref.namespace else cr_obj.metadata.namespace)
    allocations = {}
    if cr_obj.spec.interconnect_bgp_instance.evi is not None:
        allocations[api_rtrconnect.constants.Y_EVI] = cr_obj.spec.interconnect_bgp_instance.evi
    if cr_obj.spec.interconnect_bgp_instance.import_target:
        allocations[api_rtrconnect.constants.Y_IMPORTTARGET] = cr_obj.spec.interconnect_bgp_instance.import_target
    if cr_obj.spec.interconnect_bgp_instance.export_target:
        allocations[api_rtrconnect.constants.Y_EXPORTTARGET] = cr_obj.spec.interconnect_bgp_instance.export_target
    # Allocate tunnel index for VXLAN encapsulation
    if cr_obj.spec.interconnect_bgp_instance.encapsulation == api_rtrconnect.ENUM_ROUTERINTERCONNECTBGPSERVICEINSTANCE_ENCAPSULATION_VXLAN:
        tunnel_index = EdaUtils.get_tunnel_index(tunnel_index_pool=cr_obj.spec.interconnect_bgp_instance.vxlan.tunnel_index_pool, alloc_key=alloc_key)
        allocations[api_rtrstate.constants.Y_TUNNELINDEX] = tunnel_index
        allocations[api_rtrconnect.constants.Y_VNI] = cr_obj.spec.interconnect_bgp_instance.vxlan.vni

    return allocations
