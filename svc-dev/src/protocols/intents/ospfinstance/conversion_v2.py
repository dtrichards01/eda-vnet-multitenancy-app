#!/usr/bin/env python3

from utils.log import log_msg
import eda_common as eda

# try:
#     import protocols.api.v1alpha1.pysrc.ospfinstance as v1alpha1_ospfinstance
#     _V1ALPHA1_OSPFINSTANCE = v1alpha1_ospfinstance
# except ModuleNotFoundError:
#     _V1ALPHA1_OSPFINSTANCE = None
import protocols.api.v1.pysrc.ospfinstance as v1_ospfinstance
import protocols.api.v2.pysrc.ospfinstance as v2_ospfinstance
import protocols.api.v2.pysrc.ospfcommon as v2_ospfcommon


def _convert_version(val):
    """Map v1 version enum to v2. Use API enum constants per rule."""
    if val == v1_ospfinstance.ENUM_OSPFINSTANCESPECVERSION_V2:
        return v2_ospfinstance.ENUM_OSPFINSTANCESPEC_VERSION_OSPFV2
    if val == v1_ospfinstance.ENUM_OSPFINSTANCESPECVERSION_V3:
        return v2_ospfinstance.ENUM_OSPFINSTANCESPEC_VERSION_OSPFV3
    return val


def _convert_address_family(val):
    """Map v1 addressFamily enum to v2. Use API enum constants per rule."""
    if val == v1_ospfinstance.ENUM_OSPFINSTANCESPECADDRESSFAMILY_IPV4_UNICAST:
        return v2_ospfinstance.ENUM_OSPFINSTANCESPEC_ADDRESS_FAMILY_IPV4UNICAST
    if val == v1_ospfinstance.ENUM_OSPFINSTANCESPECADDRESSFAMILY_IPV6_UNICAST:
        return v2_ospfinstance.ENUM_OSPFINSTANCESPEC_ADDRESS_FAMILY_IPV6UNICAST
    return val


def convert_spec_ospfinstance_v1_to_v2(spec: v1_ospfinstance.OSPFInstanceSpec | None):
    if spec is None:
        return None
    return v2_ospfinstance.OSPFInstanceSpec(
        enabled=spec.enabled,
        version=_convert_version(spec.version),
        address_family=_convert_address_family(spec.addressFamily),
        max_ecmp=spec.maxECMP,
        reference_bandwidth_gbps=spec.refBwGbps,
        timers=v2_ospfcommon.OSPFTimers.from_input(spec.timers.to_input()) if spec.timers else None,
        max_metric=v2_ospfcommon.OSPFMaxMetric.from_input(spec.maxMetric.to_input()) if spec.maxMetric else None,
    )


def convert_from_ospfinstance_v1_to_v2(input_cr):
    log_msg('Converting OSPFInstance from v1 to v2:', dict=input_cr)
    cr = v1_ospfinstance.OSPFInstance.from_input(input_cr)
    newcr = v2_ospfinstance.OSPFInstance.from_input(input_cr)
    newcr.spec = convert_spec_ospfinstance_v1_to_v2(cr.spec)
    eda.update_cr(
        schema=v2_ospfinstance.OSPFINSTANCE_SCHEMA,
        name=newcr.metadata.name,
        labels=newcr.metadata.labels,
        annotations=newcr.metadata.annotations,
        ns=newcr.metadata.namespace,
        spec=newcr.spec.to_input(),
    )
