#!/usr/bin/env python3
import utils.exceptions as e
from services.intents.common.imports import (
    bridgeinterface as api_bridgeintf,
)
from services.intents.common.utils import EdaUtils


def validate(cr: api_bridgeintf.BridgeInterface):   # pragma: no cover
    if cr.spec.uplink and cr.spec.uplink.uplink_selectors and len(cr.spec.uplink.uplink_selectors) > 0:
        if cr.spec.uplink.uplink_vlanid == 'pool' and cr.spec.uplink.uplink_vlan_pool is None:
            raise e.InvalidInput('uplinkVLANPool is required to allocate uplinkVLANID from pool')
    if cr.spec.vlan_id:
        if cr.spec.vlan_id in ['any', 'untagged', 'null']:
            return  # valid non-numeric vlanid
        EdaUtils.parse_and_validate_vlan_segments(cr.spec.vlan_id)


def init_globals_defaults(cr: api_bridgeintf.BridgeInterface):
    # implement this
    pass
