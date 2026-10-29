#!/usr/bin/env python3

import utils.exceptions as e
from utils.ip import is_host_address as ip_is_host_address
from services.intents.common.imports import routedinterface as api_routedintf


def validate(cr: api_routedintf.RoutedInterface):
    """Validate RoutedInterface configuration."""
    if cr.spec.ipv4_addresses:
        for idx, addr in enumerate(cr.spec.ipv4_addresses):
            if addr.ip_prefix and not ip_is_host_address(addr.ip_prefix):
                raise e.InvalidInput(
                    f'ipv4Addresses[{idx}].ipPrefix "{addr.ip_prefix}": '
                    f'host bits cannot be all zero (this is a network address, not a host address)'
                )
    if cr.spec.ipv6_addresses:
        for idx, addr in enumerate(cr.spec.ipv6_addresses):
            if addr.ip_prefix and not ip_is_host_address(addr.ip_prefix):
                raise e.InvalidInput(
                    f'ipv6Addresses[{idx}].ipPrefix "{addr.ip_prefix}": '
                    f'host bits cannot be all zero (this is a network address, not a host address)'
                )


def init_globals_defaults(cr: api_routedintf.RoutedInterface):  # pragma: no cover
    # implement this
    pass
