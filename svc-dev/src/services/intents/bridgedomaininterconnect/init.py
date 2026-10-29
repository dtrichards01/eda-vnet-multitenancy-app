#!/usr/bin/env python3
import utils.exceptions as e
from services.intents.common.imports import bridgedomaininterconnect as api_bdintc


def validate(cr: api_bdintc.BridgeDomainInterconnect):
    """Validate the given CR."""
    if cr.spec.interconnect_bgp_instance.encapsulation == api_bdintc.ENUM_BRIDGEDOMAININTERCONNECTBGPSERVICEINSTANCE_ENCAPSULATION_VXLAN:
        if not cr.spec.interconnect_bgp_instance.vxlan:
            raise e.InvalidInput("VXLAN options are required when encapsulation is VXLAN")
        if cr.spec.interconnect_bgp_instance.vxlan.vni is None:
            raise e.InvalidInput("VNI is required in VXLAN options")

    if cr.spec.interconnect_bgp_instance.encapsulation == api_bdintc.ENUM_BRIDGEDOMAININTERCONNECTBGPSERVICEINSTANCE_ENCAPSULATION_MPLS:
        if not cr.spec.interconnect_bgp_instance.mpls:
            raise e.InvalidInput("MPLS options are required when encapsulation is MPLS")

    if not cr.spec.nodes and not cr.spec.node_selectors:
        raise e.InvalidInput("Either nodes or nodeSelector must be specified")


def init_globals_defaults(cr: api_bdintc.BridgeDomainInterconnect):
    """Initialize the global variables."""
    pass
