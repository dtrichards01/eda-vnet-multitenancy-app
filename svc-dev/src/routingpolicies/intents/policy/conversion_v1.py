#!/usr/bin/env python3

from utils.log import log_msg
import eda_common as eda

import routingpolicies.api.v1alpha1.pysrc.policy as v1alpha1_policy
import routingpolicies.api.v1.pysrc.policy as v1_policy

DEFAULT_ACTION = 'defaultaction'
STATEMENT = 'statement'


def convert_from_policy_v1alpha1_to_v1(input):
    log_msg('Converting Policy from v1alpha1 to v1:', dict=input)
    crold_obj = v1alpha1_policy.Policy.from_input(input)
    new_spec = None
    crnew_spec = convert_policy_spec_from_v1apha1_to_v1(crold_obj.spec)
    new_spec = crnew_spec.to_input() if crnew_spec is not None else {}
    crnew_obj = v1_policy.Policy(metadata=crold_obj.metadata,
                                 spec=new_spec,
                                 status=crold_obj.status)
    eda.update_cr(
        schema=v1_policy.POLICY_SCHEMA,
        name=crnew_obj.metadata.name,
        labels=crnew_obj.metadata.labels,
        annotations=crnew_obj.metadata.annotations,
        ns=crnew_obj.metadata.namespace,
        spec=crnew_obj.spec
    )


def convert_policy_spec_from_v1apha1_to_v1(crold_spec):
    asppath_prepend_map = build_aspath_prepend_map(crold_spec)
    if crold_spec is None:
        return None
    crnew_spec = v1_policy.PolicySpec.from_input(crold_spec.to_input())
    convert_from_v1alpha1_v1(crold_spec, asppath_prepend_map, crnew_spec=crnew_spec)
    return crnew_spec


def build_aspath_prepend_map(crold_spec):
    asppath_prepend_map = {}
    if crold_spec is not None:
        if crold_spec.defaultAction and crold_spec.defaultAction.bgp and crold_spec.defaultAction.bgp.asPathPrepend:
            asppath_prepend_map[DEFAULT_ACTION] = crold_spec.defaultAction.bgp.asPathPrepend
            crold_spec.defaultAction.bgp.asPathPrepend = None
        if crold_spec.statement:
            for stmt in crold_spec.statement:
                if stmt.action and stmt.action.bgp and stmt.action.bgp.asPathPrepend:
                    asppath_prepend_map[stmt.name] = stmt.action.bgp.asPathPrepend
                    stmt.action.bgp.asPathPrepend = None
    return asppath_prepend_map


def convert_from_v1alpha1_v1(crold_spec, asppath_prepend_map, crnew_spec):
    if crold_spec is not None:
        if crold_spec.defaultAction:
            default_action_bgp = None
            default_action_tags = None
            default_action_policy_result = None
            if crold_spec.defaultAction.bgp:
                default_action_bgp = convert_from_v1alpha1_v1_action_bgp(crold_spec.defaultAction.bgp, None, asppath_prepend_map, DEFAULT_ACTION)
            if crold_spec.defaultAction.tags and crold_spec.defaultAction.tags.tagSet:
                default_action_tags = v1_policy.TagActions(apply_tag_set=crold_spec.defaultAction.tags.tagSet)
            if crold_spec.defaultAction.policyResult:
                default_action_policy_result = convert_from_v1alpha1_v1_policyresult(crold_spec.defaultAction.policyResult)
            crnew_spec.default_action = v1_policy.Action(bgp=default_action_bgp,
                                                        policy_result=default_action_policy_result,
                                                        tags=default_action_tags)
        if crold_spec.statement:
            statement_list = []
            for statement in crold_spec.statement:
                statement_action = None
                statement_match = None
                statement_action_bgp = None
                statement_action_tags = None
                statement_action_policy_result = None
                if statement.action:
                    if statement.action.policyResult:
                        statement_action_policy_result = convert_from_v1alpha1_v1_policyresult(statement.action.policyResult)
                    if statement.action.bgp:
                        statement_action_bgp = convert_from_v1alpha1_v1_action_bgp(statement.action.bgp, statement.name, asppath_prepend_map, STATEMENT)
                    if statement.action.tags and statement.action.tags.tagSet:
                        statement_action_tags = v1_policy.TagActions(apply_tag_set=statement.action.tags.tagSet)
                    statement_action = v1_policy.Action(bgp=statement_action_bgp,
                                                        policy_result=statement_action_policy_result,
                                                        tags=statement_action_tags)
                if statement.match:
                    statement_match_bgp = None
                    families_list = None
                    statement_match_tags = None
                    statement_match_protocol = None
                    statement_match = None
                    if statement.match.bgp:
                        aspath_match = None
                        if statement.match.bgp.asPathMatch:
                            aspath_match = v1_policy.ASPathMatch(as_path_expression=statement.match.bgp.asPathMatch.asPathExpression,
                                                                 as_path_set=statement.match.bgp.asPathMatch.asPathSet,
                                                                 match_set_options=statement.match.bgp.asPathMatch.matchSetOptions)
                        statement_match_bgp = v1_policy.BGPMatch(evpn_route_types=statement.match.bgp.evpnRouteType,
                                                                 community_set=statement.match.bgp.communitySet,
                                                                 as_path_match=aspath_match)
                    if statement.match.family:
                        families_list = convert_from_v1alpha1_v1_family(statement.match.family)
                    if statement.match.tags and statement.match.tags.tagSet:
                        statement_match_tags = v1_policy.TagMatch(tag_set=statement.match.tags.tagSet)
                    if statement.match.protocol and statement.match.protocol:
                        statement_match_protocol = convert_from_v1alpha1_v1_protocol(statement.match.protocol)
                    statement_match = v1_policy.Match(protocol=statement_match_protocol, bgp=statement_match_bgp, families=families_list, prefix_set=statement.match.prefixSet, tags=statement_match_tags)
                statement_list.append(v1_policy.Statement(name=statement.name, match_=statement_match, action=statement_action))
            crnew_spec.statements = statement_list


def convert_from_v1alpha1_v1_action_bgp(bgp, stmt_name, asppath_prepend_map, type):
    aspath_prepend = None
    med = None
    communities = None
    # if bgp.asPathPrepend:
    #     aspath_prepend = v1_policy.ASPathPrepend(asn=bgp.asPathPrepend, count=None)
    if type == DEFAULT_ACTION and DEFAULT_ACTION in asppath_prepend_map:
        aspath_prepend = v1_policy.ASPathPrepend(asn=str(asppath_prepend_map[DEFAULT_ACTION]), count=None)
    elif type == STATEMENT and stmt_name in asppath_prepend_map:
        aspath_prepend = v1_policy.ASPathPrepend(asn=str(asppath_prepend_map[stmt_name]), count=None)
    if bgp.med:
        med = v1_policy.MEDAction(operation=bgp.med.operation, value_type=bgp.med.valueType,
                                  numerical_value=bgp.med.numericalValue)
    if bgp.communitySet:
        communities = v1_policy.CommunitiesAction(add_sets=bgp.communitySet.add, remove_sets=bgp.communitySet.remove, replace_sets=bgp.communitySet.replace)
    return v1_policy.BGPActions(set_local_preference=bgp.localPreference, set_origin=bgp.setOrigin,
                                as_path_prepend=aspath_prepend, as_path_replace=bgp.asPathReplace, as_path_remove=bgp.asPathRemove,
                                med=med, communities=communities, next_hop=None)


def convert_from_v1alpha1_v1_policyresult(policy_result):
    policyresult_val = None
    if policy_result == v1alpha1_policy.ENUM_ACTIONPOLICYRESULT_ACCEPT:
        policyresult_val = v1_policy.ENUM_ACTION_POLICY_RESULT_ACCEPT
    elif policy_result == v1alpha1_policy.ENUM_ACTIONPOLICYRESULT_REJECT:
        policyresult_val = v1_policy.ENUM_ACTION_POLICY_RESULT_REJECT
    else:
        policyresult_val = policy_result
    return policyresult_val


def convert_from_v1alpha1_v1_family(family):
    families_list = []
    for fam in family:
        if fam == 'ipv4unicast':
            families_list.append(v1_policy.ENUM_ADDRESSFAMILY_IPV4)
        elif fam == 'ipv6unicast':
            families_list.append(v1_policy.ENUM_ADDRESSFAMILY_IPV6)
        elif fam == 'l2vpnevpn':
            families_list.append(v1_policy.ENUM_ADDRESSFAMILY_EVPN)
    if len(families_list) == 0:
        return None
    return families_list


def convert_from_v1alpha1_v1_protocol(protocol):
    protocol_val = None
    if protocol == v1alpha1_policy.ENUM_MATCHPROTOCOL_AGGREGATE:
        protocol_val = v1_policy.ENUM_MATCH_PROTOCOL_AGGREGATE
    elif protocol == v1alpha1_policy.ENUM_MATCHPROTOCOL_BGP_EVPN_IFL_HOST:
        protocol_val = v1_policy.ENUM_MATCH_PROTOCOL_BGP_EVPN_IFL_HOST
    elif protocol == v1alpha1_policy.ENUM_MATCHPROTOCOL_LOCAL:
        protocol_val = v1_policy.ENUM_MATCH_PROTOCOL_LOCAL
    elif protocol == v1alpha1_policy.ENUM_MATCHPROTOCOL_HOST:
        protocol_val = v1_policy.ENUM_MATCH_PROTOCOL_HOST
    elif protocol == v1alpha1_policy.ENUM_MATCHPROTOCOL_OSPFV2:
        protocol_val = v1_policy.ENUM_MATCH_PROTOCOL_OSPFV2
    elif protocol == v1alpha1_policy.ENUM_MATCHPROTOCOL_OSPFV3:
        protocol_val = v1_policy.ENUM_MATCH_PROTOCOL_OSPFV3
    elif protocol == v1alpha1_policy.ENUM_MATCHPROTOCOL_STATIC:
        protocol_val = v1_policy.ENUM_MATCH_PROTOCOL_STATIC
    elif protocol == v1alpha1_policy.ENUM_MATCHPROTOCOL_GRIBI:
        protocol_val = None
    elif protocol == v1alpha1_policy.ENUM_MATCHPROTOCOL_NDK1:
        protocol_val = None
    elif protocol == v1alpha1_policy.ENUM_MATCHPROTOCOL_NDK2:
        protocol_val = None
    elif protocol == v1alpha1_policy.ENUM_MATCHPROTOCOL_LINUX:
        protocol_val = None
    else:
        protocol_val = protocol
    return protocol_val
