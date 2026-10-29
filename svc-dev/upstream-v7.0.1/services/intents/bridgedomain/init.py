#!/usr/bin/env python3
import utils.exceptions as e
from services.intents.common.imports import bridgedomain as api_bridgedomain


def validate(cr: api_bridgedomain.BridgeDomain):  # pragma: no cover
    # if type is EVPNMPLS, EncapOption are required.
    if cr.spec.type == api_bridgedomain.ENUM_BRIDGEDOMAINSPEC_TYPE_EVPNMPLS:
        if cr.spec.encap_options is None or cr.spec.encap_options.mpls is None or cr.spec.encap_options.mpls.allowed_tunnel_types is None or len(cr.spec.encap_options.mpls.allowed_tunnel_types) == 0:
            raise e.InvalidInput('allowedTunnelTypes are required for EVPNMPLS bridge domain')


def init_globals_defaults(cr: api_bridgedomain.BridgeDomain):  # pragma: no cover
    # implement this
    pass
