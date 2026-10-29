#!/usr/bin/env python3
from common.constants import PLATFORM_SRL, PLATFORM_SROS, PLATFORM_EOS, PLATFORM_NXOS, TAG_OS, V000
from .srl import SrlBaseConfigHandler, Srl000ConfigHandler
from .sros import SrosBaseConfigHandler
from .eos import EosBaseConfigHandler
from .nxos import NxosBaseConfigHandler
import utils.version as ver

_config_handlers = {
    f'{PLATFORM_SRL}Base': SrlBaseConfigHandler(),
    f'{PLATFORM_SRL}{V000}': Srl000ConfigHandler(),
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
        if ver.compare(version, '26.3.0') < 0 and ver.compare(version, '0.0.0') > 0:
            return _config_handlers[f'{PLATFORM_SRL}Base']
        return _config_handlers[f'{PLATFORM_SRL}{V000}']  # 0.0.0 and >= 26.3.0
    elif os == PLATFORM_EOS:
        return _config_handlers[PLATFORM_EOS]
    elif os == PLATFORM_NXOS:
        return _config_handlers[PLATFORM_NXOS]
    return None  # pragma: no cover
