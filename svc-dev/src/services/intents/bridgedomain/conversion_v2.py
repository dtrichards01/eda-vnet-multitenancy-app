#!/usr/bin/env python3

from utils.log import log_msg
import eda_common as eda
from utils.copy import json_deep_copy as deepcopy

import services.api.v1.pysrc.bridgedomain as v1_bd
import services.api.v2.pysrc.bridgedomain as v2_bd


def _convert_v1_type_to_v2_type(v1_as_v2_spec: dict, old_type: str):
    v1_as_v2_spec[v2_bd.constants.Y_TYPE] = v2_bd.ENUM_BRIDGEDOMAINSPEC_TYPE_SIMPLE if old_type == v1_bd.ENUM_BRIDGEDOMAINSPECTYPE_SIMPLE else old_type
    return v1_as_v2_spec


def _convert_v1_encap_options_to_v2_encap_options(v1_as_v2_spec: dict, old_vni_pool: str | None, old_tunnel_index_pool: str | None, old_vni: int | None):
    if old_vni_pool is not None:
        v1_as_v2_spec.pop(v1_bd.Y_VNIPOOL, None)
    if old_tunnel_index_pool is not None:
        v1_as_v2_spec.pop(v1_bd.Y_TUNNELINDEXPOOL, None)
    if old_vni is not None:
        v1_as_v2_spec.pop(v1_bd.Y_VNI, None)
    vxlan_encap_options = v2_bd.BridgeDomainVXLANOptions(
        vni_pool=old_vni_pool,
        tunnel_index_pool=old_tunnel_index_pool,
        vni=old_vni,
    )
    v1_as_v2_spec.pop(v2_bd.constants.Y_ENCAPOPTIONS, None)
    v1_as_v2_spec[v2_bd.constants.Y_ENCAPOPTIONS] = {v2_bd.constants.Y_VXLAN: vxlan_encap_options.to_input()}
    return v1_as_v2_spec


def _convert_v1_mac_learning_and_aging_to_v2_mac_learning(v1_as_v2_spec: dict, old_mac_learning: bool | None, old_mac_aging: int | None):
    if old_mac_learning is not None or old_mac_aging is not None:
        if old_mac_learning is not None:
            v1_as_v2_spec.pop(v1_bd.Y_MACLEARNING, None)
        if old_mac_aging is not None:
            v1_as_v2_spec.pop(v1_bd.Y_MACAGING, None)
        # old mac leaning is true by default, so if it is not set, it is true
        mac_learning_enabled = True if old_mac_learning is None else old_mac_learning
        v2_mac_learning = v2_bd.MACLearning(
            enabled=mac_learning_enabled,
            aging_time_seconds=old_mac_aging,
        ).to_input()
        v1_as_v2_spec[v2_bd.constants.Y_MACLEARNING] = v2_mac_learning
    return v1_as_v2_spec


def _convert_v1_mac_duplication_detection_to_v2_mac_duplication_detection(v1_as_v2_spec: dict, old_mac_duplication_detection: v1_bd.MACDuplicationDetection | None):
    if old_mac_duplication_detection is not None:
        v1_as_v2_spec.pop(v1_bd.Y_MACDUPLICATIONDETECTION, None)
        v2_mdd = v2_bd.MACDuplicationDetection(
            enabled=bool(old_mac_duplication_detection.enabled),
            monitoring_window_minutes=old_mac_duplication_detection.monitoringWindow,
            hold_down_time_minutes=old_mac_duplication_detection.holdDownTime,
            num_moves=old_mac_duplication_detection.numMoves,
            action=old_mac_duplication_detection.action,
        ).to_input()
        v1_as_v2_spec[v2_bd.constants.Y_MACDUPLICATIONDETECTION] = v2_mdd
    return v1_as_v2_spec


def _convert_v1_l2proxyARPND_to_v2_l2proxyARPND(v1_as_v2_spec: dict, old_l2proxyARPND: v1_bd.L2ProxyARPND | None):
    if old_l2proxyARPND is not None:
        v1_as_v2_spec.pop(v1_bd.Y_L2PROXYARPND, None)
        v2_l2proxyARPND_obj = v2_bd.L2ProxyARPND(
            max_entries=old_l2proxyARPND.tableSize,
            proxy_arp=old_l2proxyARPND.proxyARP,
            proxy_nd=old_l2proxyARPND.proxyND,
        )
        if old_l2proxyARPND.dynamicLearning is not None:
            v2_l2proxyARPND_obj.dynamic_learning = v2_bd.DynamicLearning(
                enabled=old_l2proxyARPND.dynamicLearning.enabled,
                aging_time_seconds=old_l2proxyARPND.dynamicLearning.ageTime,
                refresh_interval_seconds=old_l2proxyARPND.dynamicLearning.sendRefresh,
            )
        if old_l2proxyARPND.ipDuplication is not None:
            v2_l2proxyARPND_obj.ip_duplication = v2_bd.IPDuplication(
                enabled=old_l2proxyARPND.ipDuplication.enabled,
                monitoring_window_minutes=old_l2proxyARPND.ipDuplication.monitoringWindow,
                num_moves=old_l2proxyARPND.ipDuplication.numMoves,
                hold_down_time_minutes=old_l2proxyARPND.ipDuplication.holdDownTime,
            )
        v1_as_v2_spec[v2_bd.constants.Y_L2PROXYARPND] = v2_l2proxyARPND_obj.to_input()
    return v1_as_v2_spec


def convert_bridgedomain_spec_from_v1_to_v2(v1_spec_obj: v1_bd.BridgeDomainSpec):
    v1_as_v2_spec = v1_spec_obj.to_input()
    # convert spec.type to v2.type
    v1_as_v2_spec = _convert_v1_type_to_v2_type(v1_as_v2_spec=v1_as_v2_spec, old_type=v1_spec_obj.type)
    # convert vni, vniPool, tunnelIndexPool to v2.encapOptions
    v1_as_v2_spec = _convert_v1_encap_options_to_v2_encap_options(v1_as_v2_spec=v1_as_v2_spec, old_vni_pool=v1_spec_obj.vniPool, old_tunnel_index_pool=v1_spec_obj.tunnelIndexPool, old_vni=v1_spec_obj.vni)
    # macleaning and mac aging
    v1_as_v2_spec = _convert_v1_mac_learning_and_aging_to_v2_mac_learning(v1_as_v2_spec=v1_as_v2_spec, old_mac_learning=v1_spec_obj.macLearning, old_mac_aging=v1_spec_obj.macAging)
    # mac duplication detection
    v1_as_v2_spec = _convert_v1_mac_duplication_detection_to_v2_mac_duplication_detection(v1_as_v2_spec=v1_as_v2_spec, old_mac_duplication_detection=v1_spec_obj.macDuplicationDetection)
    # convert l2proxyARPND
    v1_as_v2_spec = _convert_v1_l2proxyARPND_to_v2_l2proxyARPND(v1_as_v2_spec=v1_as_v2_spec, old_l2proxyARPND=v1_spec_obj.l2proxyARPND)
    return v1_as_v2_spec


def _convert_to_v2(v1_spec_obj: v1_bd.BridgeDomainSpec, metadata: v1_bd.Metadata):
    v2_spec = convert_bridgedomain_spec_from_v1_to_v2(v1_spec_obj=v1_spec_obj)
    eda.update_cr(
        schema=v2_bd.BRIDGEDOMAIN_SCHEMA,
        name=metadata.name,
        labels=metadata.labels,
        annotations=metadata.annotations,
        ns=metadata.namespace,
        spec=v2_spec
    )


def convert_from_bridgedomain_v1alpha1_to_v2(input):
    log_msg('Converting BridgeDomain from v1alpha1 to v2:', dict=input)
    v1_cr_obj = v1_bd.BridgeDomain.from_input(input)
    _convert_to_v2(v1_spec_obj=v1_cr_obj.spec, metadata=v1_cr_obj.metadata)


def convert_from_bridgedomain_v1_to_v2(input):
    log_msg('Converting BridgeDomain from v1 to v2:', dict=input)
    v1_cr_obj = v1_bd.BridgeDomain.from_input(input)
    _convert_to_v2(v1_spec_obj=v1_cr_obj.spec, metadata=v1_cr_obj.metadata)
