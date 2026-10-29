#!/usr/bin/env python3
import utils.exceptions as e
import eda_common as eda
import eda_config as ecfg
from common.constants import TAG_PLATFORM, Y_SPEC
from common.metadata import Y_METADATA, Y_NAME
from filters.intents.common.filterqoscommon import Utils
from qos.intents.common.imports import (
    ingresspolicy as api_ingrplcy,
    egresspolicy as api_egrplcy,
    queue as api_queue,
    forwardingclass as api_fc,
    policydeployment as api_plcydeply,
)


SROS_PRIORITY = {
    api_egrplcy.ENUM_DROPPROBABILITYENUM_LOW: "high",
    api_egrplcy.ENUM_DROPPROBABILITYENUM_HIGH: "low",
    api_egrplcy.ENUM_DROPPROBABILITYENUM_MEDIUM: "low",
}

SROS_DROP_PROB_LEVEL_TO_REWRITE_PROFILE = {
    api_egrplcy.ENUM_DROPPROBABILITYENUM_LOW: "in-profile",
    api_egrplcy.ENUM_DROPPROBABILITYENUM_HIGH: "exceed-profile",
    api_egrplcy.ENUM_DROPPROBABILITYENUM_MEDIUM: "out-profile",
}

SROS_DROP_PROB_LEVEL_TO_SLOPE = {
    api_egrplcy.ENUM_DROPPROBABILITYWITHALLENUM_LOW: "high-slope",
    api_egrplcy.ENUM_DROPPROBABILITYWITHALLENUM_MEDIUM: "low-slope",
    api_egrplcy.ENUM_DROPPROBABILITYWITHALLENUM_HIGH: "exceed-slope",
}

SRL_DROP_PROBABILITY_LEVEL = {
    api_egrplcy.ENUM_DROPPROBABILITYENUM_LOW: "low",
    api_egrplcy.ENUM_DROPPROBABILITYENUM_HIGH: "high",
    api_egrplcy.ENUM_DROPPROBABILITYENUM_MEDIUM: "medium",
}

SRL_FC_TYPES = {
    api_ingrplcy.ENUM_FORWARDINGTYPE_UNICAST: "unicast",
    api_ingrplcy.ENUM_FORWARDINGTYPE_BROADCAST: "broadcast",
    api_ingrplcy.ENUM_FORWARDINGTYPE_MULTICAST: "multicast",
    api_ingrplcy.ENUM_FORWARDINGTYPE_UNKNOWNMULTICAST: "unknown-multicast",
    api_ingrplcy.ENUM_FORWARDINGTYPE_UNKNOWNUNICAST: "unknown-unicast"
}

SROS_FC_TYPES_TAG = {
    api_ingrplcy.ENUM_FORWARDINGTYPE_UNICAST: "policer",
    api_ingrplcy.ENUM_FORWARDINGTYPE_BROADCAST: "broadcast-policer",
    api_ingrplcy.ENUM_FORWARDINGTYPE_MULTICAST: "multicast-policer",
    api_ingrplcy.ENUM_FORWARDINGTYPE_UNKNOWNUNICAST: "unknown-policer"
}

SRL_TRAFFIC_TYPE = {
    api_egrplcy.ENUM_WREDTRAFFICTYPE_ALL: "all",
    api_egrplcy.ENUM_WREDTRAFFICTYPE_TCP: "tcp",
    api_egrplcy.ENUM_WREDTRAFFICTYPE_NONTCP: "non-tcp",
}

SRL_QOS_TAGS = {
    api_ingrplcy.ENUM_ENTRY_TYPE_IPV4: 'ipv4-policy',
    api_ingrplcy.ENUM_ENTRY_TYPE_IPV6: 'ipv6-policy',
    api_ingrplcy.ENUM_ENTRY_TYPE_DOT1P: 'dot1p-policy',
    api_ingrplcy.ENUM_ENTRY_TYPE_DSCP: 'dscp-policy'
}

SROS_UNSUPPORTED_PROP = 'sros-tags'
SRL_QOS_UNSUPPORTED_PLATFORMS = ["7215 IXS-A1", "7220 IXR-D1"]

NXOS_FC_MAP = {
    'fc0': 0,
    'fc1': 1,
    'fc2': 2,
    'fc3': 3,
    'fc4': 4,
    'fc5': 5,
    'fc6': 6,
    'fc7': 7
}

NXOS_DROP_PROBABILITY_LEVEL = {
    0: {
        api_egrplcy.ENUM_DROPPROBABILITYENUM_LOW: 0,
        api_egrplcy.ENUM_DROPPROBABILITYENUM_MEDIUM: 6,
        api_egrplcy.ENUM_DROPPROBABILITYENUM_HIGH: 1,
    },
    1: {
        api_egrplcy.ENUM_DROPPROBABILITYENUM_LOW: 10,
        api_egrplcy.ENUM_DROPPROBABILITYENUM_MEDIUM: 12,
        api_egrplcy.ENUM_DROPPROBABILITYENUM_HIGH: 14,
    },
    2: {
        api_egrplcy.ENUM_DROPPROBABILITYENUM_LOW: 18,
        api_egrplcy.ENUM_DROPPROBABILITYENUM_MEDIUM: 20,
        api_egrplcy.ENUM_DROPPROBABILITYENUM_HIGH: 22,
    },
    3: {
        api_egrplcy.ENUM_DROPPROBABILITYENUM_LOW: 26,
        api_egrplcy.ENUM_DROPPROBABILITYENUM_MEDIUM: 28,
        api_egrplcy.ENUM_DROPPROBABILITYENUM_HIGH: 30,
    },
    4: {
        api_egrplcy.ENUM_DROPPROBABILITYENUM_LOW: 34,
        api_egrplcy.ENUM_DROPPROBABILITYENUM_MEDIUM: 36,
        api_egrplcy.ENUM_DROPPROBABILITYENUM_HIGH: 38,
    },
    5: {
        api_egrplcy.ENUM_DROPPROBABILITYENUM_LOW: 40,
        api_egrplcy.ENUM_DROPPROBABILITYENUM_MEDIUM: 44,
        api_egrplcy.ENUM_DROPPROBABILITYENUM_HIGH: 47,
    },
    6: {
        api_egrplcy.ENUM_DROPPROBABILITYENUM_LOW: 48,
        api_egrplcy.ENUM_DROPPROBABILITYENUM_MEDIUM: 52,
        api_egrplcy.ENUM_DROPPROBABILITYENUM_HIGH: 55,
    },
    7: {
        api_egrplcy.ENUM_DROPPROBABILITYENUM_LOW: 56,
        api_egrplcy.ENUM_DROPPROBABILITYENUM_MEDIUM: 60,
        api_egrplcy.ENUM_DROPPROBABILITYENUM_HIGH: 63,
    }
}

NXOS_FC_DSCP_VALUES = {
    'fc0': [0, 1, 2, 3, 4, 5, 6, 7],
    'fc1': [8, 9, 10, 11, 12, 13, 14, 15],
    'fc2': [16, 17, 18, 19, 20, 21, 22, 23],
    'fc3': [24, 25, 26, 27, 28, 29, 30, 31],
    'fc4': [32, 33, 34, 35, 36, 37, 38, 39],
    'fc5': [40, 41, 42, 43, 44, 45, 46, 47],
    'fc6': [48, 49, 50, 51, 52, 53, 54, 55],
    'fc7': [56, 57, 58, 59, 60, 61, 62, 63]
}


class FcQMaps:
    def __init__(self,
                 fcQueue: dict,
                 queueFc: dict,
                 queueID: dict,
                 queueGroup: dict):
        self.fcQueue = fcQueue
        self.queueFc = queueFc
        self.queue_id = queueID
        self.queue_group = queueGroup


class QosUtils:
    @staticmethod
    def classifier_types(igr_plcy: api_ingrplcy.IngressPolicy):
        classifier_types = []
        check_dot1p = True
        check_dscp = True
        check_ipv4 = True
        check_ipv6 = True
        if igr_plcy.spec.classifier:
            for entry_obj in igr_plcy.spec.classifier.entries:
                if check_ipv4 and entry_obj.type == api_ingrplcy.ENUM_ENTRY_TYPE_IPV4:
                    classifier_types.append(api_ingrplcy.ENUM_ENTRY_TYPE_IPV4)
                    check_ipv4 = False
                    continue
                elif check_ipv6 and entry_obj.type == api_ingrplcy.ENUM_ENTRY_TYPE_IPV6:
                    classifier_types.append(api_ingrplcy.ENUM_ENTRY_TYPE_IPV6)
                    check_ipv6 = False
                    continue
                elif check_dot1p and entry_obj.type == api_ingrplcy.ENUM_ENTRY_TYPE_DOT1P:
                    classifier_types.append(api_ingrplcy.ENUM_ENTRY_TYPE_DOT1P)
                    check_dot1p = False
                    continue
                elif check_dscp and entry_obj.type == api_ingrplcy.ENUM_ENTRY_TYPE_DSCP:
                    classifier_types.append(api_ingrplcy.ENUM_ENTRY_TYPE_DSCP)
                    check_dscp = False
                    continue
                elif entry_obj.type == api_ingrplcy.ENUM_ENTRY_TYPE_AUTO:
                    if check_dot1p and QosUtils.has_dot1p_config(entry=entry_obj.dot1p_policy_entry):
                        classifier_types.append(api_ingrplcy.ENUM_ENTRY_TYPE_DOT1P)
                        check_dot1p = False
                    if check_dscp and QosUtils.has_dscp_config(entry=entry_obj.dscp_policy_entry):
                        classifier_types.append(api_ingrplcy.ENUM_ENTRY_TYPE_DSCP)
                        check_dscp = False
                    if check_ipv4 and Utils.has_ipv4_config(entry=entry_obj.ip_entry) and Utils.has_ipv6_specific_config(entry_obj.ip_entry) is False:
                        classifier_types.append(api_ingrplcy.ENUM_ENTRY_TYPE_IPV4)
                        check_ipv4 = False
                    if check_ipv6 and Utils.has_ipv6_config(entry=entry_obj.ip_entry) and Utils.has_ipv4_specific_config(entry_obj.ip_entry) is False:
                        classifier_types.append(api_ingrplcy.ENUM_ENTRY_TYPE_IPV6)
                        check_ipv6 = False
                elif check_ipv4 is False and check_ipv6 is False and check_dot1p is False and check_dscp:
                    # all classifier types are found in classifer entries
                    break
        return classifier_types

    @staticmethod
    def get_classifier_types(cr):
        """
        returns list of classifier types that input classifier can be used for.
        """
        igr_plcy = api_ingrplcy.IngressPolicy.from_input(cr)
        return QosUtils.classifier_types(igr_plcy=igr_plcy)

    @staticmethod
    def has_dot1p_config(entry: api_ingrplcy.Dot1pPolicyEntry):
        return entry is not None

    @staticmethod
    def has_dscp_config(entry: api_ingrplcy.DSCPPolicyEntry):
        return entry is not None

    @staticmethod
    def create_qos_ingress_deployment(name, node_name, intf_type=api_plcydeply.ENUM_POLICYDEPLOYMENTSPEC_INTERFACE_TYPE_ACCESS):
        spec = {
            'node': node_name,
            'ingressPolicy': name,
            'interfaceType': intf_type
        }
        eda.update_cr(schema=api_plcydeply.POLICYDEPLOYMENT_SCHEMA,
                      name=f'egr-{name}-{node_name}-{intf_type.lower()}',
                      spec=spec)

    @staticmethod
    def create_qos_egress_deployment(name, node_name, intf_type=api_plcydeply.ENUM_POLICYDEPLOYMENTSPEC_INTERFACE_TYPE_ACCESS):
        spec = {
            'node': node_name,
            'egressPolicy': name,
            'interfaceType': intf_type
        }
        eda.update_cr(schema=api_plcydeply.POLICYDEPLOYMENT_SCHEMA,
                      name=f'igr-{name}-{node_name}-{intf_type.lower()}',
                      spec=spec)

    @staticmethod
    def create_qos_policydeployment(name, node_name, intf_type=api_plcydeply.ENUM_POLICYDEPLOYMENTSPEC_INTERFACE_TYPE_ACCESS):
        spec = {
            'node': node_name,
            'egressPolicy': name,
            'interfaceType': intf_type
        }
        eda.update_cr(schema=api_plcydeply.POLICYDEPLOYMENT_SCHEMA,
                      name=f'igr-{name}-{node_name}-{intf_type.lower()}',
                      spec=spec)

    @staticmethod
    def buildForwardingClassQueueMap(forwardingClassToQueueMapping: list):
        fcQueueMap = {}
        queueFCMap = {}
        queueIdMap = {}
        queueGroupMap = {}
        if forwardingClassToQueueMapping is not None and len(forwardingClassToQueueMapping) > 0:
            for fcQ in forwardingClassToQueueMapping:
                q_cr = ecfg.get_cr(schema=api_queue.QUEUE_SCHEMA, name=fcQ.queue)
                if not q_cr:  # pragma: no cover
                    raise e.MissingDependency('Queue', fcQ.queue)
                q_obj = api_queue.Queue.from_input(q_cr)
                queueIdMap[fcQ.queue] = q_obj.spec.queue_id
                if hasattr(fcQ, 'queue_group') and fcQ.queue_group is not None:
                    queueGroupMap[q_obj.spec.queue_id] = fcQ.queue_group
                for fc_name in fcQ.forwarding_classes:
                    fc_cr = ecfg.get_cr(schema=api_fc.FORWARDINGCLASS_SCHEMA, name=fc_name)
                    if not fc_cr:  # pragma: no cover
                        raise e.MissingDependency('ForwardingClass', fc_name)
                    fc_queues = fcQueueMap.setdefault(fc_name, [])
                    fc_queues.append(q_obj)
                    q_fcs = queueFCMap.setdefault(fcQ.queue, [])
                    q_fcs.append(fc_name)

        fcQMaps = FcQMaps(fcQueue=fcQueueMap, queueFc=queueFCMap, queueID=queueIdMap, queueGroup=queueGroupMap)
        return fcQMaps

    @staticmethod
    def buildIdMapForQueueMgmt(queueManagement: list):
        queueIdMap = {}
        if queueManagement and len(queueManagement) > 0:
            for qset in queueManagement:
                for que in qset.queues:
                    if queueIdMap.get(que, None) is None:
                        q_cr = ecfg.get_cr(schema=api_queue.QUEUE_SCHEMA, name=que.queue)
                        if not q_cr:  # pragma: no cover
                            raise e.MissingDependency('Queue', que.queue)
                        q_obj = api_queue.Queue.from_input(q_cr)
                        queueIdMap[que.queue] = q_obj.spec.queue_id
        return queueIdMap

    @staticmethod
    def get_queue_cr(queue_name):
        q_cr = ecfg.get_cr(schema=api_queue.QUEUE_SCHEMA, name=queue_name)
        if not q_cr:  # pragma: no cover
            raise e.MissingDependency('Queue', queue_name)
        return api_queue.Queue.from_input(q_cr)

    @staticmethod
    def parse_ingress_policy_features(igr_plcy: api_ingrplcy.IngressPolicy):
        if igr_plcy:
            unsupported_sros_tags = set()
            if igr_plcy.spec.classifier is not None:
                for entry_obj in igr_plcy.spec.classifier.entries:
                    if entry_obj.ip_entry is not None:
                        if entry_obj.ip_entry.icmp_codes is not None:
                            unsupported_sros_tags.add(api_ingrplcy.constants.Y_ICMPCODES)
                        if entry_obj.ip_entry.icmp_type_name is not None:
                            unsupported_sros_tags.add(api_ingrplcy.constants.Y_ICMPTYPENAME)
                        if entry_obj.ip_entry.icmp_type_number is not None:
                            unsupported_sros_tags.add(api_ingrplcy.constants.Y_ICMPTYPENUMBER)
                        if entry_obj.ip_entry.first_fragment is not None:
                            unsupported_sros_tags.add(api_ingrplcy.constants.Y_FIRSTFRAGMENT)
                        if entry_obj.ip_entry.tcp_flags is not None:
                            unsupported_sros_tags.add(api_ingrplcy.constants.Y_TCPFLAGS)
                        if entry_obj.ip_entry.action is not None:
                            if entry_obj.ip_entry.action.dscp_rewrite_value is not None:
                                unsupported_sros_tags.add(api_ingrplcy.constants.Y_DSCPREWRITEVALUE)
            if igr_plcy.spec.policers is not None:
                for plcr in igr_plcy.spec.policers:
                    if plcr.min_interface_speed is not None:
                        unsupported_sros_tags.add(api_ingrplcy.constants.Y_MININTERFACESPEED)
                    if plcr.exceed_action is not None:
                        unsupported_sros_tags.add(api_ingrplcy.constants.Y_EXCEEDACTION)
                    if plcr.violate_action is not None:
                        unsupported_sros_tags.add(api_ingrplcy.constants.Y_VIOLATEACTION)

            if igr_plcy.spec.forwarding_class_to_queue_mapping and len(igr_plcy.spec.forwarding_class_to_queue_mapping) > 0:
                unsupported_sros_tags.add(api_ingrplcy.constants.Y_FORWARDINGCLASSTOQUEUEMAPPING)
            if igr_plcy.spec.queue_management and len(igr_plcy.spec.queue_management) > 0:
                unsupported_sros_tags.add(api_ingrplcy.constants.Y_QUEUEMANAGEMENT)
            return {
                SROS_UNSUPPORTED_PROP: unsupported_sros_tags
            }
        return None

    @staticmethod
    def parse_egress_policy_features(egr_plcy: api_egrplcy.EgressPolicy):
        if egr_plcy:
            unsupported_sros_tags = []
            if egr_plcy.spec.queue_management and len(egr_plcy.spec.queue_management) > 0:
                for qset in egr_plcy.spec.queue_management:
                    if qset.slope_policy_weight is not None and len(qset.wred_slope_policies) > 0:
                        for wred_slope_plcy in qset.wred_slope_policies:
                            if wred_slope_plcy.ecn is True:
                                unsupported_sros_tags.append(api_egrplcy.constants.Y_ECN)
                            if wred_slope_plcy.max_threshold_bytes is not None:
                                unsupported_sros_tags.append(api_egrplcy.constants.Y_MAXTHRESHOLDBYTES)
                            if wred_slope_plcy.min_threshold_bytes is not None:
                                unsupported_sros_tags.append(api_egrplcy.constants.Y_MINTHRESHOLDBYTES)

            return {
                SROS_UNSUPPORTED_PROP: unsupported_sros_tags
            }
        return None


class SrlUtils:
    @staticmethod
    def create_egress_fc_queue_cfg(forwardingClass: str, config: dict, queues=[]):
        fc_cfg_output = {}
        for queue in queues:
            if queue.spec.queue_type == api_queue.ENUM_QUEUESPEC_QUEUE_TYPE_NORMAL:
                if queue.spec.traffic_type == api_queue.ENUM_QUEUESPEC_TRAFFIC_TYPE_MULTICAST:
                    fc_cfg_output['multicast-queue'] = queue.metadata.name
                else:  # queue.spec.trafficType == qi.ENUM_QUEUESPECTRAFFICTYPE_UNICAST:
                    fc_cfg_output['unicast-queue'] = queue.metadata.name
                config.setdefault(f'.qos.queues.queue{{.name=="{queue.metadata.name}"}}', {'queue-index': queue.spec.queue_id})
        config.setdefault(f'.qos.forwarding-classes.forwarding-class{{.name=="{forwardingClass}"}}', {'output': fc_cfg_output})

    @staticmethod
    def create_queue_cfg(config: dict, queue_name):
        q_obj = QosUtils.get_queue_cr(queue_name=queue_name)
        if q_obj.spec.queue_type == api_queue.ENUM_QUEUESPEC_QUEUE_TYPE_PFC:
            config.setdefault(f'.qos.queues.pfc-queue{{.pfc-queue-name=="{queue_name}"}}', {'queue-index': q_obj.spec.queue_id})
        else:
            config.setdefault(f'.qos.queues.queue{{.name=="{queue_name}"}}', {'queue-index': q_obj.spec.queue_id})

    @staticmethod
    def validate_qos_support(node_cr, egr_plcy: api_egrplcy.EgressPolicy, igr_plcy: api_ingrplcy.IngressPolicy):
        if egr_plcy is not None or igr_plcy is not None:
            node_name = node_cr[Y_METADATA][Y_NAME]
            platform = node_cr[Y_SPEC].get(TAG_PLATFORM)
            if platform in SRL_QOS_UNSUPPORTED_PLATFORMS:
                raise e.InvalidInput(f'qos configuration is not supported, node "{node_name}", SRL platform: {platform}')

    @staticmethod
    def get_qos_tags(node_platform, entry_type):
        if entry_type == api_ingrplcy.ENUM_ENTRY_TYPE_DSCP and "7250" in node_platform:
            return ['ipv4-dscp-policy', 'ipv6-dscp-policy']
        else:
            return [SRL_QOS_TAGS[entry_type]]


class SrosUtils:
    @staticmethod
    def add_update_fc_config_with_params(forwardingClass: str, fc_map: dict, params: dict = None):
        fc_cfg = fc_map.setdefault(forwardingClass, {'fc-name': forwardingClass})
        if params is not None:
            for key, value in params.items():
                fc_cfg[key] = value

    @staticmethod
    def create_egress_fc_queue_cfg(fcQueueMap: dict, fc_cfgs: dict, configs: dict):
        q_cfgs = {}
        for fc_name, queues in fcQueueMap.items():
            ucast_q = None
            for queue in queues:
                if queue.spec.traffic_type == api_queue.ENUM_QUEUESPEC_TRAFFIC_TYPE_UNICAST and ucast_q is None:
                    ucast_q = queue
            if ucast_q is not None:
                q_cfg = {
                    'queue-id': ucast_q.spec.queue_id
                }
                q_cfgs[ucast_q.metadata.name] = q_cfg
                fc_cfg = fc_cfgs.get(fc_name, None)
                if fc_cfg is not None:
                    fc_cfg['queue'] = ucast_q.spec.queue_id

        if len(q_cfgs) > 0:
            configs['queue'] = list(q_cfgs.values())

    @staticmethod
    def create_ingress_fc_queue_cfg(fcQueueMap: dict):
        fc_cfgs = {}
        q_cfgs = {}
        qid_map = {}
        for fc_name, queues in fcQueueMap.items():
            fc_cfg = {"fc-name": fc_name}
            for queue in queues:
                if queue.spec.queue_type == api_queue.ENUM_QUEUESPEC_QUEUE_TYPE_PFC:
                    raise e.InvalidInput('PFC Queues are not supported on SROS')
                if queue.spec.traffic_type == api_queue.ENUM_QUEUESPEC_TRAFFIC_TYPE_UNICAST:
                    q_cfgs[queue.metadata.name] = {
                        "queue-id": queue.spec.queue_id,
                        "multipoint": False
                    }
                    fc_cfg["queue"] = queue.spec.queue_id

                if queue.spec.traffic_type == api_queue.ENUM_QUEUESPEC_TRAFFIC_TYPE_MULTICAST:
                    q_cfgs[queue.metadata.name] = {
                        "queue-id": queue.spec.queue_id,
                        "multipoint": True
                    }
                    fc_cfg["multicast-queue"] = queue.spec.queue_id
                qid_map[queue.metadata.name] = queue.spec.queue_id

            fc_cfgs[fc_name] = fc_cfg

        return fc_cfgs, q_cfgs, qid_map

    @staticmethod
    def validate_qos_support(node_cr, egr_plcy: api_egrplcy.EgressPolicy, igr_plcy: api_ingrplcy.IngressPolicy):
        # parse ingress policy to get all configuration features
        igr_features = QosUtils.parse_ingress_policy_features(igr_plcy=igr_plcy)
        if igr_features is not None:
            SrosUtils.validate_ingress_policy_support(igr_plcy=igr_plcy, igr_features=igr_features, node_cr=node_cr)
        # parse egress policy to get all configuration features
        egr_features = QosUtils.parse_egress_policy_features(egr_plcy=egr_plcy)
        if egr_features is not None:
            SrosUtils.validate_egress_policy_support(egr_plcy=egr_plcy, egr_features=egr_features, node_cr=node_cr)

    @staticmethod
    def validate_ingress_policy_support(igr_plcy: api_ingrplcy.IngressPolicy, igr_features: dict, node_cr):
        node_name = node_cr[Y_METADATA][Y_NAME]
        unsupported_tags = igr_features.get(SROS_UNSUPPORTED_PROP, [])
        policy_src = f'ingressPolicy:{igr_plcy.metadata.name}'

        if len(unsupported_tags) > 0:
            raise e.InvalidInput(f'{policy_src}, {unsupported_tags} configuration is not supported on SROS platform, node "{node_name}"')

    @staticmethod
    def validate_egress_policy_support(egr_plcy: api_egrplcy.EgressPolicy, egr_features: dict, node_cr):
        node_name = node_cr[Y_METADATA][Y_NAME]
        unsupported_tags = egr_features.get(SROS_UNSUPPORTED_PROP, [])
        policy_src = f'egressPolicy:{egr_plcy.metadata.name}'

        if len(unsupported_tags) > 0:
            raise e.InvalidInput(f'{policy_src}, {unsupported_tags} configuration is not supported on SROS platform, node "{node_name}"')


class NxosUtils:
    @staticmethod
    def get_qos_group_for_forwarding_class(fw_class: str):
        return NXOS_FC_MAP.get(fw_class, None)

    @staticmethod
    def get_drop_probability_level(fw_class, dp_level):
        qos_group = NxosUtils.get_qos_group_for_forwarding_class(fw_class=fw_class)
        q_grp_levels = NXOS_DROP_PROBABILITY_LEVEL.get(qos_group, None)
        if q_grp_levels is None:
            return 0
        else:
            return q_grp_levels[dp_level]

    @staticmethod
    def get_fw_class_dscp_values(fw_class: str):
        return NXOS_FC_DSCP_VALUES.get(fw_class, [])

    @staticmethod
    def get_class_map_path(name):
        return f'.System.ipqos-items.dflt-items.c-items.name-items.CMapInst-list{{.name=="{name}"}}'
