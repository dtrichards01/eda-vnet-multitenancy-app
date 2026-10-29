#!/usr/bin/env python3
from common.constants import PLATFORM_SRL, PLATFORM_SROS, PLATFORM_EOS, PLATFORM_NXOS, TAG_OS, V000, V24, V25, V263
from .srl import SrlV000ConfigHandler, SrlV263ConfigHandler, Srl24XXConfigHandler, Srl25XXConfigHandler
from .sros import SrosBaseConfigHandler
from .eos import EosBaseConfigHandler
from .nxos import NxosBaseConfigHandler
import utils.version as ver

_config_handlers = {
    f'{PLATFORM_SRL}{V000}': SrlV000ConfigHandler(),
    f'{PLATFORM_SRL}{V263}': SrlV263ConfigHandler(),
    f'{PLATFORM_SRL}{V25}': Srl25XXConfigHandler(),
    f'{PLATFORM_SRL}{V24}': Srl24XXConfigHandler(),
    f'{PLATFORM_SROS}Base': SrosBaseConfigHandler(),
    PLATFORM_EOS: EosBaseConfigHandler(),
    PLATFORM_NXOS: NxosBaseConfigHandler(),
}


def get_config_handler(node_cr):
    os = node_cr['spec'].get(TAG_OS)
    version = node_cr['spec'].get('version')
    if os == PLATFORM_SROS:
        return _config_handlers[f'{PLATFORM_SROS}Base']
    elif os == PLATFORM_SRL:
        if ver.compare(version, '0.0.0') == 0 or ver.compare(version, '26.7.1') >= 0:
            return _config_handlers[f'{PLATFORM_SRL}{V000}']  # 0.0.0 (latest) and >= 26.7.1
        elif ver.compare(version, '26.3.0') >= 0:
            return _config_handlers[f'{PLATFORM_SRL}{V263}']  # 26.3.x to < 26.7.1
        elif ver.compare(version, '25.3.0') >= 0:
            return _config_handlers[f'{PLATFORM_SRL}{V25}']
        return _config_handlers[f'{PLATFORM_SRL}{V24}']  # version 24 and below
    elif os == PLATFORM_EOS:
        return _config_handlers[PLATFORM_EOS]
    elif os == PLATFORM_NXOS:
        return _config_handlers[PLATFORM_NXOS]
    return None  # pragma: no cover
