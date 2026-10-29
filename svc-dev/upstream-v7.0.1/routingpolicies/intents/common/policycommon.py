#!/usr/bin/env python3
import eda_common as eda
import eda_config as ecfg
import json
import utils.exceptions as e
import routingpolicies.api.v1.pysrc.policy as pc
import routingpolicies.api.v1.pysrc.aspathset as aspsc
import routingpolicies.api.v1.pysrc.aspathsetdeployment as aspsdc
import routingpolicies.api.v1.pysrc.communityset as csc
from utils.log import log_msg
from common import constants
from routingpolicies.api.v1.pysrc.aspathset import ASPATHSET_SCHEMA
from routingpolicies.api.v1.pysrc.aspathsetdeployment import ASPATHSETDEPLOYMENT_SCHEMA
from routingpolicies.api.v1.pysrc.policy import Policy, POLICY_SCHEMA
from routingpolicies.api.v1.pysrc.communityset import CommunitySet, COMMUNITYSET_SCHEMA
from routingpolicies.api.v1.pysrc.prefixset import PrefixSet, PREFIXSET_SCHEMA
from utils.ip import getipprefix_withoutmask, is_ipv4, is_ipv6

DEFAULTACTION = 'def-a'
STATEMENTACTION = 'st-a'
REMOVE = 'rm'
STATEMENTMATCH = 'st-m'


class SrlPolicyCommon:
    def build_action_communities(self, communities, bgp_cfg: dict):
        if validate_communities(communities) is False:  # pragma: no cover
            raise e.InvalidInput(f'cannot have a mix of community set types within an action in a single statement. Also community sets of type {csc.ENUM_COMMUNITYSETSPEC_TYPE_EXTENDED} or {csc.ENUM_COMMUNITYSETSPEC_TYPE_STANDARD} support one operation in a single statement or action')
        hybrid_cfg = {}
        if communities.add_sets:
            commset_obj = get_communityset_obj(communities.add_sets[0])
            if commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_HYBRID:
                hybrid_cfg['add'] = get_commuityset_name(commset_obj)
            else:
                commset_action_cfg = {
                    "operation": "add",
                    "method": "reference",
                    "referenced-sets": [get_commuityset_name(commset_obj)]
                }
                if commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_EXTENDED:
                    bgp_cfg['extended-community'] = commset_action_cfg
                elif commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_STANDARD:
                    bgp_cfg['standard-community'] = commset_action_cfg
                elif commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_LARGE:  # pragma: no cover
                    raise e.InvalidInput(f'communityset of type {csc.ENUM_COMMUNITYSETSPEC_TYPE_LARGE} is not supported on {constants.PLATFORM_SRL} in the addSets parameter, {commset_obj.metadata.name}')
        if communities.remove_sets:
            commset_obj = get_communityset_obj(communities.remove_sets[0])
            if commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_HYBRID:
                hybrid_cfg['remove'] = get_commuityset_name(commset_obj)
            else:
                commset_action_cfg = {
                    "operation": "remove",
                    "method": "reference",
                    "referenced-sets": [get_commuityset_name(commset_obj)]
                }
                if commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_EXTENDED:
                    bgp_cfg['extended-community'] = commset_action_cfg
                elif commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_STANDARD:
                    bgp_cfg['standard-community'] = commset_action_cfg
                elif commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_LARGE:  # pragma: no cover
                    raise e.InvalidInput(f'communityset of type {csc.ENUM_COMMUNITYSETSPEC_TYPE_LARGE} is not supported on {constants.PLATFORM_SRL} in the removeSets parameter, {commset_obj.metadata.name}')
        if communities.replace_sets:
            commset_obj = get_communityset_obj(communities.replace_sets[0])
            if commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_HYBRID:
                hybrid_cfg['replace'] = get_commuityset_name(commset_obj)
            else:
                commset_action_cfg = {
                    "operation": "replace",
                    "method": "reference",
                    "referenced-sets": [get_commuityset_name(commset_obj)]
                }
                if commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_EXTENDED:
                    bgp_cfg['extended-community'] = commset_action_cfg
                elif commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_STANDARD:
                    bgp_cfg['standard-community'] = commset_action_cfg
                elif commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_LARGE:  # pragma: no cover
                    raise e.InvalidInput(f'communityset of type {csc.ENUM_COMMUNITYSETSPEC_TYPE_LARGE} is not supported on {constants.PLATFORM_SRL} in the replaceSets parameter, {commset_obj.metadata.name}')
        if len(hybrid_cfg) > 0:
            bgp_cfg['communities'] = hybrid_cfg

    def build_statement_match_communityset(self, commset_name: str, match_bgp_cfg: dict):
        commset_obj = get_communityset_obj(commset_name)
        if commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_HYBRID:
            match_bgp_cfg['community-set'] = get_commuityset_name(commset_obj)
        elif commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_EXTENDED:
            extcommset_cfg = {}
            extcommset_cfg['extended-community-set'] = get_commuityset_name(commset_obj)
            self.build_matchsetoptions_cfg(commset_obj, commset_config=extcommset_cfg)
            match_bgp_cfg['extended-community'] = extcommset_cfg
        elif commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_STANDARD:
            stdcommset_cfg = {}
            stdcommset_cfg['standard-community-set'] = get_commuityset_name(commset_obj)
            self.build_matchsetoptions_cfg(commset_obj, commset_config=stdcommset_cfg)
            match_bgp_cfg['standard-community'] = stdcommset_cfg
        elif commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_LARGE:  # pragma: no cover
            raise e.InvalidInput(f'communityset of type {csc.ENUM_COMMUNITYSETSPEC_TYPE_LARGE} is not supported on {constants.PLATFORM_SRL} in the replaceSets parameter, {commset_obj.metadata.name}')

    def build_matchsetoptions_cfg(self, commset_obj: CommunitySet, commset_config: dict):
        if commset_obj.spec.match_set_options:
            if commset_obj.spec.match_set_options == csc.ENUM_COMMUNITYSETSPEC_MATCH_SET_OPTIONS_ALL:
                commset_config['match-set-options'] = "all"
            elif commset_obj.spec.match_set_options == csc.ENUM_COMMUNITYSETSPEC_MATCH_SET_OPTIONS_ANY:  # pragma: no cover
                commset_config['match-set-options'] = "any"
            elif commset_obj.spec.match_set_options == csc.ENUM_COMMUNITYSETSPEC_MATCH_SET_OPTIONS_INVERT:  # pragma: no cover
                commset_config['match-set-options'] = "invert"


class SrosPolicyCommon:
    def build_bgp_aspathaction_config(self, aspath_name: str, remove_path: bool, replace_path, configs: list):
        if remove_path is not None and remove_path is True:
            aspath_cfg = {
                'name': aspath_name,
                'expression': "null"
            }
        if replace_path is not None:
            expr_str = ' '.join(str(num) for num in replace_path)
            aspath_cfg = {
                'name': aspath_name,
                'expression': expr_str
            }
        configs.append({
            'path': f'.configure.policy-options.as-path{{.name=="{aspath_name}"}}',
            'operation': 'Create',
            'config': json.dumps(aspath_cfg)})

    def build_med_config(self, bgpaction_obj, bgpmed_config: dict):
        if bgpaction_obj.med.value_type == pc.ENUM_MEDACTION_VALUE_TYPE_IGP:
            if bgpaction_obj.med.operation == pc.ENUM_MEDACTION_OPERATION_SET:
                bgpmed_config['set'] = 'igp'
            elif bgpaction_obj.med.operation == pc.ENUM_MEDACTION_OPERATION_ADD:
                bgpmed_config['adjust'] = '_med_+_igp_'
            elif bgpaction_obj.med.operation == pc.ENUM_MEDACTION_OPERATION_SUBTRACT:
                bgpmed_config['adjust'] = '_med_-_igp_'
        elif bgpaction_obj.med.value_type == pc.ENUM_MEDACTION_VALUE_TYPE_FIXED:
            if bgpaction_obj.med.numerical_value is None:  # pragma: no cover
                raise e.InvalidInput(f'numericalValue parameter must be specified in bgp med when valueType is {pc.ENUM_MEDACTION_VALUE_TYPE_FIXED} in {POLICY_SCHEMA.kind} ')
            bgpmed_config['set'] = bgpaction_obj.med.numerical_value

    def build_action_communities(self, communities, bgp_cfg: dict):
        if validate_communities(communities) is False:  # pragma: no cover
            raise e.InvalidInput(f'cannot have a mix of community set types within an action in a single statement. Also community sets of type {csc.ENUM_COMMUNITYSETSPEC_TYPE_EXTENDED} support one operation in a single statement or action')
        hybrid_cfg = {}
        if communities.add_sets:
            commset_obj = get_communityset_obj(communities.add_sets[0])
            if commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_EXTENDED or commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_STANDARD or commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_LARGE:  # pragma: no cover
                raise e.InvalidInput(f'community set of type {csc.ENUM_COMMUNITYSETSPEC_TYPE_EXTENDED}, {csc.ENUM_COMMUNITYSETSPEC_TYPE_STANDARD} or {csc.ENUM_COMMUNITYSETSPEC_TYPE_LARGE} used in a statement action or default action is not supported on {constants.PLATFORM_SROS} platform, {commset_obj.metadata.name}')
            if commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_HYBRID:
                hybrid_cfg['add'] = [get_commuityset_name(commset_obj)]
        if communities.remove_sets:
            commset_obj = get_communityset_obj(communities.remove_sets[0])
            if commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_EXTENDED or commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_STANDARD or commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_LARGE:  # pragma: no cover
                raise e.InvalidInput(f'community set of type {csc.ENUM_COMMUNITYSETSPEC_TYPE_EXTENDED}, {csc.ENUM_COMMUNITYSETSPEC_TYPE_STANDARD} or {csc.ENUM_COMMUNITYSETSPEC_TYPE_LARGE} used in a statement action or default action is not supported on {constants.PLATFORM_SROS} platform, {commset_obj.metadata.name}')
            if commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_HYBRID:
                hybrid_cfg['remove'] = [get_commuityset_name(commset_obj)]
        if communities.replace_sets:
            commset_obj = get_communityset_obj(communities.replace_sets[0])
            if commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_EXTENDED or commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_STANDARD or commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_LARGE:  # pragma: no cover
                raise e.InvalidInput(f'community set of type {csc.ENUM_COMMUNITYSETSPEC_TYPE_EXTENDED}, {csc.ENUM_COMMUNITYSETSPEC_TYPE_STANDARD} or {csc.ENUM_COMMUNITYSETSPEC_TYPE_LARGE} used in a statement action or default action is not supported on {constants.PLATFORM_SROS} platform, {commset_obj.metadata.name}')
            if commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_HYBRID:
                hybrid_cfg['replace'] = [get_commuityset_name(commset_obj)]
        if len(hybrid_cfg) > 0:
            bgp_cfg['community'] = hybrid_cfg

    def build_statement_match_communityset(self, commset_name: str, from_cfg: dict):
        commset_obj = get_communityset_obj(commset_name)
        if commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_HYBRID:
            hybrid_cfg = {}
            hybrid_cfg['name'] = get_commuityset_name(commset_obj)
            from_cfg['community'] = hybrid_cfg
        elif commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_EXTENDED:
            from_cfg['extended-community-set'] = get_commuityset_name(commset_obj)
            self.build_matchsetoptions_cfg(commset_obj, commset_config=from_cfg)
        elif commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_STANDARD or commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_LARGE:  # pragma: no cover
            raise e.InvalidInput(f'communityset of type {csc.ENUM_COMMUNITYSETSPEC_TYPE_STANDARD} or {csc.ENUM_COMMUNITYSETSPEC_TYPE_LARGE} is not supported on {constants.PLATFORM_SROS} in the replaceSets parameter, {commset_obj.metadata.name}')

    def build_matchsetoptions_cfg(self, commset_obj: CommunitySet, commset_config: dict):
        if commset_obj.spec.match_set_options:
            if commset_obj.spec.match_set_options == csc.ENUM_COMMUNITYSETSPEC_MATCH_SET_OPTIONS_ALL:
                commset_config['extended-community-set-options'] = "all"
            elif commset_obj.spec.match_set_options == csc.ENUM_COMMUNITYSETSPEC_MATCH_SET_OPTIONS_ANY:  # pragma: no cover
                commset_config['extended-community-set-options'] = "any"
            elif commset_obj.spec.match_set_options == csc.ENUM_COMMUNITYSETSPEC_MATCH_SET_OPTIONS_INVERT:  # pragma: no cover
                commset_config['extended-community-set-options'] = "invert"


class JunosPolicyCommon:
    def build_bgp_aspathaction_config(self, aspath_name: str, remove_path: bool, replace_path, configs: list):
        aspath_cfg = {'name': aspath_name}
        if remove_path is not None and remove_path is True:
            aspath_cfg['path'] = 'null'
        elif replace_path is not None:
            aspath_cfg['path'] = ' '.join(str(num) for num in replace_path)
        configs.append({
            'path': f'.configuration.policy-options.as-path{{.name=="{aspath_name}"}}',
            'operation': 'Create',
            'config': json.dumps(aspath_cfg)})

    def build_med_config(self, bgpaction_obj, metric_cfg: dict):
        if bgpaction_obj.med.value_type == pc.ENUM_MEDACTION_VALUE_TYPE_IGP:
            if bgpaction_obj.med.operation == pc.ENUM_MEDACTION_OPERATION_SET:
                metric_cfg['igp'] = [None]
            elif bgpaction_obj.med.operation in (
                pc.ENUM_MEDACTION_OPERATION_ADD,
                pc.ENUM_MEDACTION_OPERATION_SUBTRACT,
            ):  # pragma: no cover
                raise e.InvalidInput(
                    f'bgp med operation {bgpaction_obj.med.operation} with valueType IGP '
                    f'is not supported on {constants.PLATFORM_JUNOS}')
        elif bgpaction_obj.med.value_type == pc.ENUM_MEDACTION_VALUE_TYPE_FIXED:
            if bgpaction_obj.med.numerical_value is None:  # pragma: no cover
                raise e.InvalidInput(
                    f'numericalValue parameter must be specified in bgp med when valueType is '
                    f'{pc.ENUM_MEDACTION_VALUE_TYPE_FIXED} in {POLICY_SCHEMA.kind}')
            if bgpaction_obj.med.operation == pc.ENUM_MEDACTION_OPERATION_SET:
                metric_cfg['metric'] = bgpaction_obj.med.numerical_value
            elif bgpaction_obj.med.operation == pc.ENUM_MEDACTION_OPERATION_ADD:
                metric_cfg['add'] = bgpaction_obj.med.numerical_value
            elif bgpaction_obj.med.operation == pc.ENUM_MEDACTION_OPERATION_SUBTRACT:
                metric_cfg['subtract'] = bgpaction_obj.med.numerical_value

    def build_action_communities(self, communities, then_cfg: dict):
        if validate_communities(communities) is False:  # pragma: no cover
            raise e.InvalidInput(
                f'cannot have a mix of community set types within an action in a single statement. '
                f'Also community sets of type {csc.ENUM_COMMUNITYSETSPEC_TYPE_EXTENDED} support one '
                f'operation in a single statement or action')
        community_list = then_cfg.setdefault('community', [])
        if communities.add_sets:
            commset_obj = get_communityset_obj(communities.add_sets[0])
            if commset_obj.spec.type != csc.ENUM_COMMUNITYSETSPEC_TYPE_HYBRID:  # pragma: no cover
                raise e.InvalidInput(
                    f'community set of type {commset_obj.spec.type} used in addSets is not supported '
                    f'on {constants.PLATFORM_JUNOS} platform, {commset_obj.metadata.name}')
            community_list.append({
                'choice-ident': 'add',
                'community-name': get_commuityset_name(commset_obj),
            })
        if communities.remove_sets:
            commset_obj = get_communityset_obj(communities.remove_sets[0])
            if commset_obj.spec.type != csc.ENUM_COMMUNITYSETSPEC_TYPE_HYBRID:  # pragma: no cover
                raise e.InvalidInput(
                    f'community set of type {commset_obj.spec.type} used in removeSets is not supported '
                    f'on {constants.PLATFORM_JUNOS} platform, {commset_obj.metadata.name}')
            community_list.append({
                'choice-ident': 'delete',
                'community-name': get_commuityset_name(commset_obj),
            })
        if communities.replace_sets:
            commset_obj = get_communityset_obj(communities.replace_sets[0])
            if commset_obj.spec.type != csc.ENUM_COMMUNITYSETSPEC_TYPE_HYBRID:  # pragma: no cover
                raise e.InvalidInput(
                    f'community set of type {commset_obj.spec.type} used in replaceSets is not supported '
                    f'on {constants.PLATFORM_JUNOS} platform, {commset_obj.metadata.name}')
            community_list.append({
                'choice-ident': 'set',
                'community-name': get_commuityset_name(commset_obj),
            })

    def build_statement_match_communityset(self, commset_name: str, from_cfg: dict):
        commset_obj = get_communityset_obj(commset_name)
        if commset_obj.spec.type == csc.ENUM_COMMUNITYSETSPEC_TYPE_HYBRID:
            from_cfg['community'] = [get_commuityset_name(commset_obj)]
        elif commset_obj.spec.type in (
            csc.ENUM_COMMUNITYSETSPEC_TYPE_EXTENDED,
            csc.ENUM_COMMUNITYSETSPEC_TYPE_STANDARD,
            csc.ENUM_COMMUNITYSETSPEC_TYPE_LARGE,
        ):  # pragma: no cover
            raise e.InvalidInput(
                f'communityset of type {commset_obj.spec.type} is not supported on '
                f'{constants.PLATFORM_JUNOS}, {commset_obj.metadata.name}')


class NxosPolicyCommon:  # pragma: no cover
    def build_bgp_aspathstatement_config(self, aspath_name, statement_cfg):
        statement_cfg['mrtacclist-items'] = {
            'rsrtAsPathAccAtt-items': {
                'RsRtAsPathAccAtt-list': [
                    {
                        "tDn": f'/System/rpm-items/accesslist-items/Rule-list[name="{aspath_name}"]'
                    }
                ]
            }
        }

    def build_bgp_aspathreplace_config(self, replace_cfg: list, node_name, statement_cfg):
        if len(replace_cfg) > 1:
            raise e.InvalidInput(f'Items in asPathReplace list cannot be more 1 for {constants.PLATFORM_NXOS}, {node_name}')
        statement_cfg['setaspathreplace-items'] = {
            "matchAsnList": replace_cfg[0],
            "matchPrivateAs": False,
            "replaceAsn": "",
            "replaceType": "local-as"
        }

    def build_bgp_aspathprepend_config(self, prepend_cfg, statement_cfg):
        pass
        # statement_cfg['setaspathprepend-items'] = {
        #     "as": prepend_cfg
        # }

    def build_bgp_aspathremove_config(self, aspath_remove, statement_cfg):
        pass


def get_commuityset_name(commset_obj: CommunitySet):
    if commset_obj.spec.configured_name:
        commset_name = commset_obj.spec.configured_name
    else:
        commset_name = commset_obj.metadata.name
    return commset_name


def get_communityset_obj(commset_name: str):
    commset_cr = ecfg.get_cr(schema=COMMUNITYSET_SCHEMA, name=commset_name)
    if not commset_cr:  # pragma: no cover
        raise e.InvalidInput(f'CommunitySet {commset_name} cannot be resolved')
    return CommunitySet.from_input(commset_cr)


def validate_communities(communities):
    if is_all_hybrid_communitysets(communities):
        return True
    addsetexists = False
    removesetexists = False
    replacesetexists = False
    if communities.add_sets is not None and len(communities.add_sets) > 0:
        addsetexists = True
    if communities.remove_sets is not None and len(communities.remove_sets) > 0:
        removesetexists = True
    if communities.replace_sets is not None and len(communities.replace_sets) > 0:
        replacesetexists = True
    if (addsetexists is True and removesetexists is True and replacesetexists is True) or (addsetexists is True and removesetexists is True) or \
       (addsetexists is True and replacesetexists is True) or (removesetexists is True and replacesetexists is True):  # pragma: no cover
        return False
    else:
        return True


def is_all_hybrid_communitysets(communities):
    nonhybridexists = False
    if communities.add_sets is not None:
        commset_obj = get_communityset_obj(communities.add_sets[0])
        if commset_obj.spec.type != csc.ENUM_COMMUNITYSETSPEC_TYPE_HYBRID:
            nonhybridexists = True
    if communities.remove_sets is not None:
        commset_obj = get_communityset_obj(communities.remove_sets[0])
        if commset_obj.spec.type != csc.ENUM_COMMUNITYSETSPEC_TYPE_HYBRID:
            nonhybridexists = True
    if communities.replace_sets is not None:
        commset_obj = get_communityset_obj(communities.replace_sets[0])
        if commset_obj.spec.type != csc.ENUM_COMMUNITYSETSPEC_TYPE_HYBRID:
            nonhybridexists = True
    if nonhybridexists is True:
        return False
    else:
        return True


def get_prefixset_name_fromcr(prefixset_name: str):
    prefixset_cr = ecfg.get_cr(schema=PREFIXSET_SCHEMA, name=prefixset_name)
    if not prefixset_cr:  # pragma: no cover
        raise e.InvalidInput(f'PrefixSet {prefixset_name} cannot be resolved')
    prefixset_obj = PrefixSet.from_input(prefixset_cr)
    if prefixset_obj.spec.configured_name:
        prefixset_name = prefixset_obj.spec.configured_name
    else:
        prefixset_name = prefixset_obj.metadata.name
    return prefixset_name


def prefix_set_contains_family(prefixset_name: str, family: str) -> bool:
    prefixset_cr = ecfg.get_cr(schema=PREFIXSET_SCHEMA, name=prefixset_name)
    if not prefixset_cr:
        return False
    prefixset_obj = PrefixSet.from_input(prefixset_cr)
    for aprefix in prefixset_obj.spec.prefixes:
        prefix_addr = getipprefix_withoutmask(aprefix.prefix)
        if family == 'ipv4' and is_ipv4(prefix_addr):
            return True
        if family == 'ipv6' and is_ipv6(prefix_addr):
            return True
    return False


def get_junos_prefix_list_name(prefixset_name: str, ipv6: bool) -> str:
    base = get_prefixset_name_fromcr(prefixset_name)
    return f'{base}-v6' if ipv6 else f'{base}-v4'


def get_bgp_aspath_name(policy_obj: Policy, type: str, stmt_no: str):
    aspath_name = None
    if type == DEFAULTACTION:
        aspath_name = f'{policy_obj.metadata.name}-{DEFAULTACTION}'
    elif type == STATEMENTACTION:
        aspath_name = f'{policy_obj.metadata.name}-{STATEMENTACTION}-{stmt_no}'
    elif type == STATEMENTMATCH:
        aspath_name = f'{policy_obj.metadata.name}-{STATEMENTMATCH}-{stmt_no}'
    elif type == REMOVE:
        aspath_name = f'{policy_obj.metadata.name}-{REMOVE}'
    return aspath_name


def create_bgp_aspathset_cr(policy_obj: Policy, aspath_name: str, asPathMatchExpression: str):
    aspathset_spec = {}
    aspathset_spec[aspsc.constants.Y_REGEXMODE] = aspsc.ENUM_ASPATHSETSPEC_REGEX_MODE_ASN
    aspathset_members_list = [asPathMatchExpression]
    aspathset_spec[aspsc.constants.Y_MEMBERS] = aspathset_members_list
    log_msg(f"ASPathSet name: {aspath_name} spec:", dict=aspathset_spec)
    eda.update_cr(
        schema=ASPATHSET_SCHEMA,
        name=aspath_name,
        spec=aspathset_spec,
        labels=get_policy_labels(policy_obj))


def create_bgp_aspathsetdeployment_cr(policy_obj: Policy, aspathset_name: str, node_name: str):
    aspathsetdeployment_spec = {}
    aspathsetdeployment_spec[aspsdc.constants.Y_ASPATHSET] = aspathset_name
    aspathsetdeployment_spec[aspsdc.constants.Y_NODE] = node_name
    log_msg(f"ASPathSetDeployment name: {aspathset_name} node_name {node_name} spec:", dict=aspathsetdeployment_spec)
    eda.update_cr(
        schema=ASPATHSETDEPLOYMENT_SCHEMA,
        name=f'{aspathset_name}-{node_name}',
        spec=aspathsetdeployment_spec,
        labels=get_policy_labels(policy_obj))


def get_policy_labels(policy_obj: Policy):
    policy_labels = {}
    if policy_obj.metadata.labels is not None:
        policy_labels = policy_obj.metadata.labels.copy()
    return policy_labels


def get_policy_name_on_node(policy_obj):
    if policy_obj.spec and policy_obj.spec.configured_name:
        return policy_obj.spec.configured_name
    else:
        return policy_obj.metadata.name


def get_policy_name_on_node_fromcrlist(policy_list: list):
    node_policy_list = []
    for policy_name in policy_list:
        node_policy_list.append(get_policy_name_on_node_fromcrname(policy_name))
    return node_policy_list


def get_policy_name_on_node_fromcrname(policy_name: str):
    policy_cr = ecfg.get_cr(schema=POLICY_SCHEMA, name=policy_name)
    if not policy_cr:  # pragma: no cover
        raise e.InvalidInput(f'Policy {policy_name} cannot be resolved')
    policy_obj = Policy.from_input(policy_cr)
    return get_policy_name_on_node(policy_obj)
    # if policy_obj.spec and policy_obj.spec.configuredName:
    #     return policy_obj.spec.configuredName
    # else:
    #     return policy_obj.metadata.name


def is_int_value(x):
    try:
        int(x)
        return True
    except (TypeError, ValueError):  # pragma: no cover
        return False
