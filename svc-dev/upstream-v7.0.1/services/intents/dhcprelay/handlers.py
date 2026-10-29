#!/usr/bin/env python3
from common.constants import PLATFORM_SRL, PLATFORM_SROS, TAG_OS
from .srl import SrlBaseConfigHandler
from .sros import SrosBaseConfigHandler

_config_handlers = {
    f'{PLATFORM_SRL}Base': SrlBaseConfigHandler(),
    f'{PLATFORM_SROS}Base': SrosBaseConfigHandler(),
}


def get_config_handler(node_cr):
    os = node_cr['spec'].get(TAG_OS)
    # version = node_cr['spec'].get('version')
    if os == PLATFORM_SROS:
        return _config_handlers[f'{PLATFORM_SROS}Base']
    elif os == PLATFORM_SRL:
        return _config_handlers[f'{PLATFORM_SRL}Base']
    return None  # pragma: no cover
