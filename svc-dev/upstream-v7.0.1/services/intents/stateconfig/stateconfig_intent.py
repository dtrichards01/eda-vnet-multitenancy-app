#!/usr/bin/env python3
# script to handle StateConfig cr
import eda_state as estate
import json
from utils.log import log_msg
from services.intents.common.imports import stateconfig as api_stateconfig


def process_state_cr(cr):
    log_msg('StateConfig CR:', dict=cr)
    cr_obj = api_stateconfig.StateConfig.from_input(cr)
    for cfg in cr_obj.spec.configs:
        estate.update_db(path=cfg.path, value=json.loads(cfg.config))
