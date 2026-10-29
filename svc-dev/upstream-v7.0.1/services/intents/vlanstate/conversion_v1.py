#!/usr/bin/env python3

from utils.log import log_msg
import eda_common as eda

import services.api.v1alpha1.pysrc.vlanstate as v1alpha1_vlanstate
import services.api.v1.pysrc.vlanstate as v1_vlanstate


def convert_from_vlanstate_v1alpha1(input):
    log_msg('Converting VLANState from v1alpha1 to v1:', dict=input)
    cr = v1alpha1_vlanstate.VLANState.from_input(input)
    # do any conversion required here, followed by recreating the cr in the new version
    eda.update_cr(
        schema=v1_vlanstate.VLANSTATE_SCHEMA,
        name=cr.metadata.name,
        labels=cr.metadata.labels,
        annotations=cr.metadata.annotations,
        ns=cr.metadata.namespace,
        spec=cr.spec.to_input()
    )
