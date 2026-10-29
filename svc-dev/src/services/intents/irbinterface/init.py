#!/usr/bin/env python3

import utils.exceptions as e
from utils.ip import is_host_address as ip_is_host_address
from services.intents.common.imports import irbinterface as api_irbintf


def _validate_index_allocation(cr: api_irbintf.IRBInterface):
    ia = cr.spec.index_allocation
    if ia is None:
        return
    mode = ia.mode or api_irbintf.ENUM_INDEXALLOCATION_MODE_GLOBALPOOL
    if mode == api_irbintf.ENUM_INDEXALLOCATION_MODE_MANUAL and ia.index is None:
        raise e.InvalidInput(
            'indexAllocation.index is required when indexAllocation.mode is Manual'
        )


def validate(cr: api_irbintf.IRBInterface):
    """Validate IRBInterface configuration."""
    _validate_index_allocation(cr)
    # Validate anycast configuration for SRL platforms
    if cr.spec.ip_addresses:
        for idx, addr in enumerate(cr.spec.ip_addresses):
            # Check IPv4 addresses
            if addr.ipv4_address and hasattr(addr.ipv4_address, 'anycast') and addr.ipv4_address.anycast is False:
                if addr.node is None or addr.node == "":
                    raise e.InvalidInput(
                        f'When anycast is false for IPv4 address "{addr.ipv4_address.ip_prefix}", '
                        f'node must be specified (at ipAddresses[{idx}])'
                    )

            # Check IPv6 addresses
            if addr.ipv6_address and hasattr(addr.ipv6_address, 'anycast') and addr.ipv6_address.anycast is False:
                if addr.node is None or addr.node == "":
                    raise e.InvalidInput(
                        f'When anycast is false for IPv6 address "{addr.ipv6_address.ip_prefix}", '
                        f'node must be specified (at ipAddresses[{idx}])'
                    )

            if addr.ipv4_address and addr.ipv4_address.ip_prefix and not ip_is_host_address(addr.ipv4_address.ip_prefix):
                raise e.InvalidInput(
                    f'ipAddresses[{idx}].ipv4Address.ipPrefix "{addr.ipv4_address.ip_prefix}": '
                    f'host bits cannot be all zero (this is a network address, not a host address)'
                )
            if addr.ipv6_address and addr.ipv6_address.ip_prefix and not ip_is_host_address(addr.ipv6_address.ip_prefix):
                raise e.InvalidInput(
                    f'ipAddresses[{idx}].ipv6Address.ipPrefix "{addr.ipv6_address.ip_prefix}": '
                    f'host bits cannot be all zero (this is a network address, not a host address)'
                )


def init_globals_defaults(cr: api_irbintf.IRBInterface):  # pragma: no cover
    # implement this
    pass
