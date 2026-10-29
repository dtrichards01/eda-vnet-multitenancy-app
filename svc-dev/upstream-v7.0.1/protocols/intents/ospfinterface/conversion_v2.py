#!/usr/bin/env python3

from utils.log import log_msg
import eda_common as eda

import protocols.api.v1.pysrc.ospfinterface as v1_ospfinterface
import protocols.api.v1.pysrc.ospfcommon as v1_ospfcommon
import protocols.api.v2.pysrc.ospfinterface as v2_ospfinterface
import protocols.api.v2.pysrc.ospfcommon as v2_ospfcommon


def _convert_interface_kind_peer(val):
    """Map v1 interfaceKind enum to v2. Use API enum constants per rule."""
    if val == v1_ospfinterface.ENUM_OSPFINTERFACESPECINTERFACEKIND_ROUTEDINTERFACE:
        return v2_ospfinterface.ENUM_OSPFINTERFACESPEC_INTERFACE_KIND_ROUTEDINTERFACE
    # v1 OSPFInterface only defines ROUTEDINTERFACE; other values pass through
    return val


def _bfd_v1_to_v2(ospf_bfd: v1_ospfcommon.OspfBFD | None):
    """Take v1 OspfBFD; return v2 OspfBFD via constructor."""
    if ospf_bfd is None:
        return None
    return v2_ospfcommon.OspfBFD(
        enabled=ospf_bfd.enabled,
        strict_mode=ospf_bfd.strictMode,
        strict_mode_hold_down_seconds=ospf_bfd.strictModeHoldDownSec,
    )


def convert_spec_ospfinterface_v1_to_v2(spec: v1_ospfinterface.OSPFInterfaceSpec | None):
    if spec is None:
        return None
    return v2_ospfinterface.OSPFInterfaceSpec(
        interface_kind=_convert_interface_kind_peer(spec.interfaceKind),
        interface=spec.interface,
        ospf_area=spec.ospfArea,
        ospf_instance=spec.ospfInstance,
        type=spec.type,
        bfd=_bfd_v1_to_v2(spec.ospfBFD),
        passive=spec.passive,
        metric=spec.metric,
        mtu=spec.mtu,
        hello_interval_seconds=spec.helloIntervalSec,
        dead_interval_seconds=spec.deadIntervalSec,
    )


def convert_from_ospfinterface_v1_to_v2(input_cr):
    log_msg('Converting OSPFInterface from v1 to v2:', dict=input_cr)
    cr = v1_ospfinterface.OSPFInterface.from_input(input_cr)
    newcr = v2_ospfinterface.OSPFInterface.from_input(input_cr)
    newcr.spec = convert_spec_ospfinterface_v1_to_v2(cr.spec)
    eda.update_cr(
        schema=v2_ospfinterface.OSPFINTERFACE_SCHEMA,
        name=newcr.metadata.name,
        labels=newcr.metadata.labels,
        annotations=newcr.metadata.annotations,
        ns=newcr.metadata.namespace,
        spec=newcr.spec.to_input(),
    )
