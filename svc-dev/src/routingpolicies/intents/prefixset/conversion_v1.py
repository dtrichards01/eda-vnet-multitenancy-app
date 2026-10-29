#!/usr/bin/env python3

from utils.log import log_msg
import eda_common as eda

import routingpolicies.api.v1alpha1.pysrc.prefixset as v1alpha1_prefixset
import routingpolicies.api.v1.pysrc.prefixset as v1_prefixset


def convert_from_prefixset_v1alpha1_to_v1(input):
    log_msg('Converting PrefixSet from v1alpha1 to v1:', dict=input)
    crold_obj = v1alpha1_prefixset.PrefixSet.from_input(input)
    crnew_obj = v1_prefixset.PrefixSet.from_input(input)
    convert_from_v1alpha1_v1(crold_obj, crnew_obj=crnew_obj)
    eda.update_cr(
        schema=v1_prefixset.PREFIXSET_SCHEMA,
        name=crnew_obj.metadata.name,
        labels=crnew_obj.metadata.labels,
        annotations=crnew_obj.metadata.annotations,
        ns=crnew_obj.metadata.namespace,
        spec=crnew_obj.spec.to_input()
    )


def convert_from_v1alpha1_v1(crold_obj, crnew_obj):
    crnew_spec = convert_prefixset_spec_from_v1alpha1_v1(crold_spec=crold_obj.spec)
    crnew_obj.spec = crnew_spec


def convert_prefixset_spec_from_v1alpha1_v1(crold_spec):
    crnew_spec = None
    if crold_spec is not None and crold_spec.prefix is not None:
        prefix_list = []
        for prefix in crold_spec.prefix:
            prefix_list.append(v1_prefixset.Prefix(prefix=prefix.prefix, start_range=prefix.startRange, end_range=prefix.endRange, exact=prefix.exact))
        crnew_spec = v1_prefixset.PrefixSetSpec(prefixes=prefix_list, configured_name=crold_spec.configuredName)
    return crnew_spec
