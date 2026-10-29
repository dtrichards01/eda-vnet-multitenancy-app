#!/usr/bin/env python3
from common.constants import PLATFORM_SRL, PLATFORM_SROS
from .srl import SrlStateHandler
from .sros import SrosStateHandler

_state_handlers = {
    PLATFORM_SRL: SrlStateHandler(),
    PLATFORM_SROS: SrosStateHandler(),
}


def get_state_handler(os) -> SrlStateHandler | SrosStateHandler | None:
    return _state_handlers.get(os, None)
