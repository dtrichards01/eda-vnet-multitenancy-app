#!/usr/bin/env python3

from utils.log import log_msg
import eda_common as eda

import protocols.api.v1alpha1.pysrc.bgpgroup as v1alpha1_bgpgroup
import protocols.api.v1.pysrc.bgpgroup as v1_bgpgroup
from protocols.intents.common import conversioncommon


def convert_from_bgpgroup_v1alpha1(input):
    log_msg('Converting BGPGroup from v1alpha1 to v1:', dict=input)
    crold_obj = v1alpha1_bgpgroup.BGPGroup.from_input(input)
    crnew_obj = v1_bgpgroup.BGPGroup.from_input(input)
    # conversioncommon.convert_from_v1alpha1(crold_obj, crnew_obj=crnew_obj)
    crnew_spec = convert_bgpgroup_spec_from_v1alpha1_v1(crold_obj.spec, crnew_obj.spec)
    eda.update_cr(
        schema=v1_bgpgroup.BGPGROUP_SCHEMA,
        name=crnew_obj.metadata.name,
        labels=crnew_obj.metadata.labels,
        annotations=crnew_obj.metadata.annotations,
        ns=crnew_obj.metadata.namespace,
        spec=crnew_spec.to_input(),
    )


def convert_bgpgroup_spec_from_v1alpha1_v1(v1alpha1_spec, v1_spec) -> v1_bgpgroup.BGPGroupSpec | None:
    return conversioncommon.convert_from_v1alpha1(v1alpha1_spec, v1_spec)
