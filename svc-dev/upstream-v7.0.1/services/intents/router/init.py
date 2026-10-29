#!/usr/bin/env python3

import utils.exceptions as e
from services.intents.common.imports import router as api_router


def validate(cr: api_router.Router):  # pragma: no cover
    if cr.spec.type == api_router.ENUM_ROUTERSPEC_TYPE_EVPNMPLS or cr.spec.type == api_router.ENUM_ROUTERSPEC_TYPE_IPVPN:
        if cr.spec.encap_options is None or cr.spec.encap_options.mpls is None or cr.spec.encap_options.mpls.allowed_tunnel_types is None or len(cr.spec.encap_options.mpls.allowed_tunnel_types) == 0:
            raise e.InvalidInput('allowedTunnelTypes are required for EVPNMPLS or IPVPN router')


def init_globals_defaults(cr: api_router.Router):  # pragma: no cover
    # implement this
    pass
