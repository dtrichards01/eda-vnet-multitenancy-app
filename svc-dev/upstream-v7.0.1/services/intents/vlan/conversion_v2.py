#!/usr/bin/env python3

from utils.log import log_msg
import eda_common as eda
import services.api.v1.pysrc.vlan as v1_vlan
import services.api.v2.pysrc.vlan as v2_vlan

from services.intents.bridgeinterface.conversion_v2 import (
    convert_v1_ingress_from_v1_to_v2,
    convert_v1_egress_from_v1_to_v2,
    convert_v1_macdd_to_v2_macdd
)


def convert_vlan_spec_from_v1_to_v2(v1_spec_obj: v1_vlan.VLANSpec):
    v1_as_v2_spec = v1_spec_obj.to_input()
    if v1_spec_obj.uplink is not None:
        v2_uplink = v2_vlan.Uplink(
            uplink_selectors=v1_spec_obj.uplink.uplinkSelector,
            uplink_vlan_pool=v1_spec_obj.uplink.uplinkVLANPool,
            uplink_vlanid=v1_spec_obj.uplink.uplinkVLANID,
        )
        # uplink ingress egreee conversion
        if v1_spec_obj.uplink.egress is not None:
            v2_uplink.egress = convert_v1_egress_from_v1_to_v2(old_egress=v1_spec_obj.uplink.egress)
        if v1_spec_obj.uplink.ingress is not None:
            v2_uplink.ingress = convert_v1_ingress_from_v1_to_v2(old_ingress=v1_spec_obj.uplink.ingress)
        v1_as_v2_spec[v2_vlan.constants.Y_UPLINK] = v2_uplink.to_input()
    # vlan ingress egreee conversion
    if v1_spec_obj.ingress is not None:
        v2_ingress = convert_v1_ingress_from_v1_to_v2(old_ingress=v1_spec_obj.ingress)
        v1_as_v2_spec[v2_vlan.constants.Y_INGRESS] = v2_ingress.to_input()
    if v1_spec_obj.egress is not None:
        v2_egress = convert_v1_egress_from_v1_to_v2(old_egress=v1_spec_obj.egress)
        v1_as_v2_spec[v2_vlan.constants.Y_EGRESS] = v2_egress.to_input()

    if v1_as_v2_spec.get(v1_vlan.Y_INTERFACESELECTOR, None) is not None:
        v1_as_v2_spec[v2_vlan.constants.Y_INTERFACESELECTORS] = v1_as_v2_spec.pop(v1_vlan.Y_INTERFACESELECTOR)

    if v1_spec_obj.macDuplicationDetectionAction is not None:
        convert_v1_macdd_to_v2_macdd(v1_as_v2_spec=v1_as_v2_spec, old_type=v1_spec_obj.macDuplicationDetectionAction)
    return v1_as_v2_spec


def _convert_to_v2(v1_cr_obj: v1_vlan.VLAN):
    v2_spec = convert_vlan_spec_from_v1_to_v2(v1_spec_obj=v1_cr_obj.spec)
    eda.update_cr(
        schema=v2_vlan.VLAN_SCHEMA,
        name=v1_cr_obj.metadata.name,
        labels=v1_cr_obj.metadata.labels,
        annotations=v1_cr_obj.metadata.annotations,
        ns=v1_cr_obj.metadata.namespace,
        spec=v2_spec
    )


def convert_from_vlan_v1alpha1_to_v2(input):
    log_msg('Converting VLAN from v1alpha1 to v2:', dict=input)
    v1_cr_obj = v1_vlan.VLAN.from_input(input)
    _convert_to_v2(v1_cr_obj=v1_cr_obj)


def convert_from_vlan_v1_to_v2(input):
    log_msg('Converting VLAN from v1 to v2:', dict=input)
    v1_cr_obj = v1_vlan.VLAN.from_input(input)
    _convert_to_v2(v1_cr_obj=v1_cr_obj)
