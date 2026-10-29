#!/usr/bin/env python3

from utils.log import log_msg
import eda_common as eda
import services.api.v1.pysrc.dhcprelay as v1_dhcprelay
import services.api.v2.pysrc.dhcprelay as v2_dhcprelay


def convert_dhcprelay_spec_from_v1_to_v2(v1_spec_obj: v1_dhcprelay.DHCPRelaySpec):
    v1_as_v2_spec = v1_spec_obj.to_input()
    # convert irbInterfaceSelector to irbInterfaceSelectors
    if v1_as_v2_spec.get(v1_dhcprelay.Y_IRBINTERFACESELECTOR, None) is not None:
        v1_as_v2_spec[v2_dhcprelay.constants.Y_IRBINTERFACESELECTORS] = v1_as_v2_spec.pop(v1_dhcprelay.Y_IRBINTERFACESELECTOR)
    # convert routedInterfaceSelector to routedInterfaceSelectors
    if v1_as_v2_spec.get(v1_dhcprelay.Y_ROUTEDINTERFACESELECTOR, None) is not None:
        v1_as_v2_spec[v2_dhcprelay.constants.Y_ROUTEDINTERFACESELECTORS] = v1_as_v2_spec.pop(v1_dhcprelay.Y_ROUTEDINTERFACESELECTOR)
    return v1_as_v2_spec


def _convert_to_v2(v1_cr_obj: v1_dhcprelay.DHCPRelay):
    v2_spec = convert_dhcprelay_spec_from_v1_to_v2(v1_spec_obj=v1_cr_obj.spec)
    eda.update_cr(
        schema=v2_dhcprelay.DHCPRELAY_SCHEMA,
        name=v1_cr_obj.metadata.name,
        labels=v1_cr_obj.metadata.labels,
        annotations=v1_cr_obj.metadata.annotations,
        ns=v1_cr_obj.metadata.namespace,
        spec=v2_spec
    )


def convert_from_dhcprelay_v1alpha1_to_v2(input):
    log_msg('Converting DHCPRelay from v1alpha1 to v2:', dict=input)
    v1_cr_obj = v1_dhcprelay.DHCPRelay.from_input(input)
    _convert_to_v2(v1_cr_obj=v1_cr_obj)


def convert_from_dhcprelay_v1_to_v2(input):
    log_msg('Converting DHCPRelay from v1 to v2:', dict=input)
    v1_cr_obj = v1_dhcprelay.DHCPRelay.from_input(input)
    _convert_to_v2(v1_cr_obj=v1_cr_obj)
