#!/usr/bin/env python3
import eda_config as ecfg
import utils.exceptions as e
# from services.api.v1.pysrc.routerinterconnect import (
#     RouterInterconnect,
#     ENUM_ROUTERINTERCONNECTBGPSERVICEINSTANCEENCAPSULATION_VXLAN,
#     ENUM_ROUTERINTERCONNECTBGPSERVICEINSTANCEENCAPSULATION_MPLS,
# )
# from common.constants import TUNNEL_IDX_POOL
from services.intents.common.imports import routerinterconnect as api_rtrconnect


def validate(cr: api_rtrconnect.RouterInterconnect):
    """Validate the given CR."""
    # Validate that either import/export targets or policies are specified
    # has_targets = cr.spec.interconnectBGPInstance.importTarget or cr.spec.interconnectBGPInstance.exportTarget
    # has_policies = cr.spec.interconnectBGPInstance.importPolicy or cr.spec.interconnectBGPInstance.exportPolicy

    # if not has_targets and not has_policies:
    #     raise e.InvalidInput("Either import/export targets or import/export policies must be specified")
    if cr.spec.interconnect_bgp_instance.control_plane == api_rtrconnect.ENUM_ROUTERINTERCONNECTBGPSERVICEINSTANCE_CONTROL_PLANE_IPVPN:
        if cr.spec.interconnect_bgp_instance.encapsulation != api_rtrconnect.ENUM_ROUTERINTERCONNECTBGPSERVICEINSTANCE_ENCAPSULATION_MPLS:
            raise e.InvalidInput("IPVPN control plane requires MPLS encapsulation")

    # Validate encapsulation-specific options
    if cr.spec.interconnect_bgp_instance.encapsulation == api_rtrconnect.ENUM_ROUTERINTERCONNECTBGPSERVICEINSTANCE_ENCAPSULATION_VXLAN:
        if not cr.spec.interconnect_bgp_instance.vxlan:
            raise e.InvalidInput("VXLAN options are required when encapsulation is VXLAN")
        if cr.spec.interconnect_bgp_instance.vxlan.vni is None:
            raise e.InvalidInput("VNI is required in VXLAN options")

    if cr.spec.interconnect_bgp_instance.encapsulation == api_rtrconnect.ENUM_ROUTERINTERCONNECTBGPSERVICEINSTANCE_ENCAPSULATION_MPLS:
        if not cr.spec.interconnect_bgp_instance.mpls:
            raise e.InvalidInput("MPLS options are required when encapsulation is MPLS")

    # Validate that either nodes or nodeSelector is specified
    if not cr.spec.nodes and not cr.spec.node_selectors:
        raise e.InvalidInput("Either nodes or nodeSelector must be specified")

    # Validate route distinguisher - either rdPool or assignedNumber must be specified
    has_rd_pool = cr.spec.interconnect_bgp_instance.route_distinguisher.rd_pool
    has_assigned_number = cr.spec.interconnect_bgp_instance.route_distinguisher.assigned_number

    if not has_rd_pool and not has_assigned_number:
        raise e.InvalidInput("Either rdPool or assignedNumber must be specified in route distinguisher")


def init_globals_defaults(cr: api_rtrconnect.RouterInterconnect):
    pass
