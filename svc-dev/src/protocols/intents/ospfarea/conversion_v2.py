#!/usr/bin/env python3

from utils.log import log_msg
import eda_common as eda

import protocols.api.v1.pysrc.ospfarea as v1_oa
import protocols.api.v2.pysrc.ospfarea as v2_oa


def convert_spec_ospfarea_v1_to_v2(spec: v1_oa.OSPFAreaSpec | None):
    if spec is None:
        return None
    return v2_oa.OSPFAreaSpec(
        area_id=spec.areaId,
        area_type=spec.areaType,
    )


def convert_from_ospfarea_v1_to_v2(input_cr):
    log_msg('Converting OSPFArea from v1 to v2:', dict=input_cr)
    cr = v1_oa.OSPFArea.from_input(input_cr)
    newcr = v2_oa.OSPFArea.from_input(input_cr)
    newcr.spec = convert_spec_ospfarea_v1_to_v2(cr.spec)
    eda.update_cr(
        schema=v2_oa.OSPFAREA_SCHEMA,
        name=newcr.metadata.name,
        labels=newcr.metadata.labels,
        annotations=newcr.metadata.annotations,
        ns=newcr.metadata.namespace,
        spec=newcr.spec.to_input(),
    )
