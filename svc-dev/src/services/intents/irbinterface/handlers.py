#!/usr/bin/env python3
from common.constants import PLATFORM_SRL, PLATFORM_SROS, PLATFORM_EOS, PLATFORM_NXOS, TAG_OS, V23, V24
from .srl import *
from .sros import *
from .eos import EosBaseConfigHandler
from .nxos import NxosBaseConfigHandler
# import utils.version as ver

_config_handlers = {
    f'{PLATFORM_SROS}{V23}': Sros23XXConfigHandler(),
    f'{PLATFORM_SRL}{V24}': Srl24XXConfigHandler(),
    PLATFORM_EOS: EosBaseConfigHandler(),
    PLATFORM_NXOS: NxosBaseConfigHandler(),
}


def get_config_handler(node_cr):
    os = node_cr['spec'].get(TAG_OS)
    # version = node_cr['spec'].get('version')
    if os == PLATFORM_SROS:
        return _config_handlers[f'{PLATFORM_SROS}{V23}']
    elif os == PLATFORM_SRL:
        return _config_handlers[f'{PLATFORM_SRL}{V24}']  # 0.0.0 and > 24
    elif os == PLATFORM_EOS:
        return _config_handlers[PLATFORM_EOS]
    elif os == PLATFORM_NXOS:
        return _config_handlers[PLATFORM_NXOS]
    return None  # pragma: no cover
