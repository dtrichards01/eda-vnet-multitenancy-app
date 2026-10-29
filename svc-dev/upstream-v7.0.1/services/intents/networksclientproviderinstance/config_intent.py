#!/usr/bin/env python3
import eda_config as ecfg

from utils.log import log_msg

from services.api.v2.pysrc.networksclientproviderinstance import NetworksClientProviderInstance
from services.intents.networksclientproviderinstance.init import validate
from services.intents.networksclientproviderinstance.eda import NetworksClientProviderInstanceHandler


def process_cr(cr):
    log_msg('NetworksClientProviderInstance CR:', dict=cr)
    instance = NetworksClientProviderInstance.from_input(cr)
    if instance is None:
        return
    validate(instance)
    NetworksClientProviderInstanceHandler().handle_cr(instance)
