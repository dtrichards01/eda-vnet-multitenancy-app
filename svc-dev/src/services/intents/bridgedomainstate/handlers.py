#!/usr/bin/env python3
from common.constants import PLATFORM_SRL, PLATFORM_SROS, PLATFORM_EOS, PLATFORM_NXOS
from services.intents.bridgedomainstate.common import BridgeDomainStateHandler
from .srl import SrlBaseStateHandler
from .sros import SrosBaseStateHandler
from .eos import EosBaseStateHandler
from .nxos import NxosBaseStateHandler


_state_handlers = {
    f'{PLATFORM_SRL}Base': SrlBaseStateHandler(),
    f'{PLATFORM_SROS}Base': SrosBaseStateHandler(),
    PLATFORM_EOS: EosBaseStateHandler(),
    PLATFORM_NXOS: NxosBaseStateHandler(),
}


def get_state_handler(os: str) -> BridgeDomainStateHandler:
    if os == PLATFORM_SROS:
        return _state_handlers[f'{PLATFORM_SROS}Base']
    elif os == PLATFORM_SRL:
        return _state_handlers[f'{PLATFORM_SRL}Base']
    elif os == PLATFORM_EOS:
        return _state_handlers[PLATFORM_EOS]
    elif os == PLATFORM_NXOS:
        return _state_handlers[PLATFORM_NXOS]
    return None  # pragma: no cover
