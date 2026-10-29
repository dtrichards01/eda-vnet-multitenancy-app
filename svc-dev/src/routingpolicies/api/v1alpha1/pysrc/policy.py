#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *

ENUM_MATCHPROTOCOL_AGGREGATE = 'AGGREGATE'
ENUM_MATCHPROTOCOL_ARP_ND = 'ARP_ND'
ENUM_MATCHPROTOCOL_BGP = 'BGP'
ENUM_MATCHPROTOCOL_BGP_EVPN = 'BGP_EVPN'
ENUM_MATCHPROTOCOL_BGP_EVPN_IFF = 'BGP_EVPN_IFF'
ENUM_MATCHPROTOCOL_BGP_EVPN_IFL_HOST = 'BGP_EVPN_IFL_HOST'
ENUM_MATCHPROTOCOL_DHCP = 'DHCP'
ENUM_MATCHPROTOCOL_GRIBI = 'GRIBI'
ENUM_MATCHPROTOCOL_HOST = 'HOST'
ENUM_MATCHPROTOCOL_ISIS = 'ISIS'
ENUM_MATCHPROTOCOL_LOCAL = 'LOCAL'
ENUM_MATCHPROTOCOL_LINUX = 'LINUX'
ENUM_MATCHPROTOCOL_NDK1 = 'NDK1'
ENUM_MATCHPROTOCOL_NDK2 = 'NDK2'
ENUM_MATCHPROTOCOL_OSPFV2 = 'OSPFV2'
ENUM_MATCHPROTOCOL_OSPFV3 = 'OSPFV3'
ENUM_MATCHPROTOCOL_STATIC = 'STATIC'

ENUM_ASPATHMATCHMATCHSETOPTIONS_ANY = 'Any'
ENUM_ASPATHMATCHMATCHSETOPTIONS_ALL = 'All'
ENUM_ASPATHMATCHMATCHSETOPTIONS_INVERT = 'Invert'

ENUM_ACTIONPOLICYRESULT_ACCEPT = 'accept'
ENUM_ACTIONPOLICYRESULT_REJECT = 'reject'
ENUM_ACTIONPOLICYRESULT_NEXTPOLICY = 'NextPolicy'
ENUM_ACTIONPOLICYRESULT_NEXTSTATEMENT = 'NextStatement'

ENUM_BGPACTIONSSETORIGIN_EGP = 'egp'
ENUM_BGPACTIONSSETORIGIN_IGP = 'igp'
ENUM_BGPACTIONSSETORIGIN_INCOMPLETE = 'incomplete'

ENUM_MEDACTIONOPERATION_SET = 'Set'
ENUM_MEDACTIONOPERATION_ADD = 'Add'
ENUM_MEDACTIONOPERATION_SUBTRACT = 'Subtract'

ENUM_MEDACTIONVALUETYPE_FIXED = 'Fixed'
ENUM_MEDACTIONVALUETYPE_IGP = 'IGP'
Y_STATEMENT = 'statement'
Y_DEFAULTACTION = 'defaultAction'
Y_CONFIGUREDNAME = 'configuredName'
Y_MATCH = 'match'
Y_ACTION = 'action'
Y_PROTOCOL = 'protocol'
Y_BGP = 'bgp'
Y_FAMILY = 'family'
Y_PREFIXSET = 'prefixSet'
Y_TAGS = 'tags'
Y_TAGSET = 'tagSet'
Y_ASPATHEXPRESSION = 'asPathExpression'
Y_ASPATHSET = 'asPathSet'
Y_MATCHSETOPTIONS = 'matchSetOptions'
Y_EVPNROUTETYPE = 'evpnRouteType'
Y_COMMUNITYSET = 'communitySet'
Y_ASPATHMATCH = 'asPathMatch'
Y_POLICYRESULT = 'policyResult'
Y_LOCALPREFERENCE = 'localPreference'
Y_SETORIGIN = 'setOrigin'
Y_ASPATHPREPEND = 'asPathPrepend'
Y_ASPATHREPLACE = 'asPathReplace'
Y_ASPATHREMOVE = 'asPathRemove'
Y_MED = 'med'
Y_ADD = 'add'
Y_REMOVE = 'remove'
Y_REPLACE = 'replace'
Y_OPERATION = 'operation'
Y_VALUETYPE = 'valueType'
Y_NUMERICALVALUE = 'numericalValue'
# Package objects (GVK Schemas)
POLICY_SCHEMA = eda.Schema(group='routingpolicies.eda.nokia.com', version='v1alpha1', kind='Policy')


class ASPathMatch:
    def __init__(
        self,
        asPathExpression: str | None = None,
        asPathSet: str | None = None,
        matchSetOptions: str | None = None,
    ):
        self.asPathExpression = asPathExpression
        self.asPathSet = asPathSet
        self.matchSetOptions = matchSetOptions

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.asPathExpression is not None:
            _rval[Y_ASPATHEXPRESSION] = self.asPathExpression
        if self.asPathSet is not None:
            _rval[Y_ASPATHSET] = self.asPathSet
        if self.matchSetOptions is not None:
            _rval[Y_MATCHSETOPTIONS] = self.matchSetOptions
        return _rval

    @staticmethod
    def from_input(obj) -> 'ASPathMatch | None':
        if obj:
            _asPathExpression = obj.get(Y_ASPATHEXPRESSION)
            _asPathSet = obj.get(Y_ASPATHSET)
            _matchSetOptions = obj.get(Y_MATCHSETOPTIONS)
            return ASPathMatch(
                asPathExpression=_asPathExpression,
                asPathSet=_asPathSet,
                matchSetOptions=_matchSetOptions,
            )
        return None  # pragma: no cover


class CommunitySetAction:
    def __init__(
        self,
        add: list[str] | None = None,
        remove: list[str] | None = None,
        replace: list[str] | None = None,
    ):
        self.add = add
        self.remove = remove
        self.replace = replace

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.add is not None:
            _rval[Y_ADD] = self.add
        if self.remove is not None:
            _rval[Y_REMOVE] = self.remove
        if self.replace is not None:
            _rval[Y_REPLACE] = self.replace
        return _rval

    @staticmethod
    def from_input(obj) -> 'CommunitySetAction | None':
        if obj:
            _add = obj.get(Y_ADD)
            _remove = obj.get(Y_REMOVE)
            _replace = obj.get(Y_REPLACE)
            return CommunitySetAction(
                add=_add,
                remove=_remove,
                replace=_replace,
            )
        return None  # pragma: no cover


class MEDAction:
    def __init__(
        self,
        operation: str | None = None,
        valueType: str | None = None,
        numericalValue: int | None = None,
    ):
        self.operation = operation
        self.valueType = valueType
        self.numericalValue = numericalValue

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.operation is not None:
            _rval[Y_OPERATION] = self.operation
        if self.valueType is not None:
            _rval[Y_VALUETYPE] = self.valueType
        if self.numericalValue is not None:
            _rval[Y_NUMERICALVALUE] = self.numericalValue
        return _rval

    @staticmethod
    def from_input(obj) -> 'MEDAction | None':
        if obj:
            _operation = obj.get(Y_OPERATION)
            _valueType = obj.get(Y_VALUETYPE)
            _numericalValue = obj.get(Y_NUMERICALVALUE)
            return MEDAction(
                operation=_operation,
                valueType=_valueType,
                numericalValue=_numericalValue,
            )
        return None  # pragma: no cover


class BGPActions:
    def __init__(
        self,
        localPreference: int | None = None,
        setOrigin: str | None = None,
        asPathPrepend: int | None = None,
        asPathReplace: list[int] | None = None,
        asPathRemove: bool | None = None,
        med: MEDAction | None = None,
        communitySet: CommunitySetAction | None = None,
    ):
        self.localPreference = localPreference
        self.setOrigin = setOrigin
        self.asPathPrepend = asPathPrepend
        self.asPathReplace = asPathReplace
        self.asPathRemove = asPathRemove
        self.med = med
        self.communitySet = communitySet

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.localPreference is not None:
            _rval[Y_LOCALPREFERENCE] = self.localPreference
        if self.setOrigin is not None:
            _rval[Y_SETORIGIN] = self.setOrigin
        if self.asPathPrepend is not None:
            _rval[Y_ASPATHPREPEND] = self.asPathPrepend
        if self.asPathReplace is not None:
            _rval[Y_ASPATHREPLACE] = self.asPathReplace
        if self.asPathRemove is not None:
            _rval[Y_ASPATHREMOVE] = self.asPathRemove
        if self.med is not None:
            _rval[Y_MED] = self.med.to_input()
        if self.communitySet is not None:
            _rval[Y_COMMUNITYSET] = self.communitySet.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'BGPActions | None':
        if obj:
            _localPreference = obj.get(Y_LOCALPREFERENCE)
            _setOrigin = obj.get(Y_SETORIGIN)
            _asPathPrepend = obj.get(Y_ASPATHPREPEND)
            _asPathReplace = obj.get(Y_ASPATHREPLACE)
            _asPathRemove = obj.get(Y_ASPATHREMOVE)
            _med = MEDAction.from_input(obj.get(Y_MED))
            _communitySet = CommunitySetAction.from_input(obj.get(Y_COMMUNITYSET))
            return BGPActions(
                localPreference=_localPreference,
                setOrigin=_setOrigin,
                asPathPrepend=_asPathPrepend,
                asPathReplace=_asPathReplace,
                asPathRemove=_asPathRemove,
                med=_med,
                communitySet=_communitySet,
            )
        return None  # pragma: no cover


class TagActions:
    def __init__(
        self,
        tagSet: str | None = None,
    ):
        self.tagSet = tagSet

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.tagSet is not None:
            _rval[Y_TAGSET] = self.tagSet
        return _rval

    @staticmethod
    def from_input(obj) -> 'TagActions | None':
        if obj:
            _tagSet = obj.get(Y_TAGSET)
            return TagActions(
                tagSet=_tagSet,
            )
        return None  # pragma: no cover


class Action:
    def __init__(
        self,
        bgp: BGPActions | None = None,
        policyResult: str | None = None,
        tags: TagActions | None = None,
    ):
        self.bgp = bgp
        self.policyResult = policyResult
        self.tags = tags

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.bgp is not None:
            _rval[Y_BGP] = self.bgp.to_input()
        if self.policyResult is not None:
            _rval[Y_POLICYRESULT] = self.policyResult
        if self.tags is not None:
            _rval[Y_TAGS] = self.tags.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'Action | None':
        if obj:
            _bgp = BGPActions.from_input(obj.get(Y_BGP))
            _policyResult = obj.get(Y_POLICYRESULT)
            _tags = TagActions.from_input(obj.get(Y_TAGS))
            return Action(
                bgp=_bgp,
                policyResult=_policyResult,
                tags=_tags,
            )
        return None  # pragma: no cover


class BGPMatch:
    def __init__(
        self,
        evpnRouteType: list[int] | None = None,
        communitySet: str | None = None,
        asPathMatch: ASPathMatch | None = None,
    ):
        self.evpnRouteType = evpnRouteType
        self.communitySet = communitySet
        self.asPathMatch = asPathMatch

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.evpnRouteType is not None:
            _rval[Y_EVPNROUTETYPE] = self.evpnRouteType
        if self.communitySet is not None:
            _rval[Y_COMMUNITYSET] = self.communitySet
        if self.asPathMatch is not None:
            _rval[Y_ASPATHMATCH] = self.asPathMatch.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'BGPMatch | None':
        if obj:
            _evpnRouteType = obj.get(Y_EVPNROUTETYPE)
            _communitySet = obj.get(Y_COMMUNITYSET)
            _asPathMatch = ASPathMatch.from_input(obj.get(Y_ASPATHMATCH))
            return BGPMatch(
                evpnRouteType=_evpnRouteType,
                communitySet=_communitySet,
                asPathMatch=_asPathMatch,
            )
        return None  # pragma: no cover


class TagMatch:
    def __init__(
        self,
        tagSet: str | None = None,
    ):
        self.tagSet = tagSet

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.tagSet is not None:
            _rval[Y_TAGSET] = self.tagSet
        return _rval

    @staticmethod
    def from_input(obj) -> 'TagMatch | None':
        if obj:
            _tagSet = obj.get(Y_TAGSET)
            return TagMatch(
                tagSet=_tagSet,
            )
        return None  # pragma: no cover


class Match:
    def __init__(
        self,
        protocol: str | None = None,
        bgp: BGPMatch | None = None,
        family: list[str] | None = None,
        prefixSet: str | None = None,
        tags: TagMatch | None = None,
    ):
        self.protocol = protocol
        self.bgp = bgp
        self.family = family
        self.prefixSet = prefixSet
        self.tags = tags

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.protocol is not None:
            _rval[Y_PROTOCOL] = self.protocol
        if self.bgp is not None:
            _rval[Y_BGP] = self.bgp.to_input()
        if self.family is not None:
            _rval[Y_FAMILY] = self.family
        if self.prefixSet is not None:
            _rval[Y_PREFIXSET] = self.prefixSet
        if self.tags is not None:
            _rval[Y_TAGS] = self.tags.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'Match | None':
        if obj:
            _protocol = obj.get(Y_PROTOCOL)
            _bgp = BGPMatch.from_input(obj.get(Y_BGP))
            _family = obj.get(Y_FAMILY)
            _prefixSet = obj.get(Y_PREFIXSET)
            _tags = TagMatch.from_input(obj.get(Y_TAGS))
            return Match(
                protocol=_protocol,
                bgp=_bgp,
                family=_family,
                prefixSet=_prefixSet,
                tags=_tags,
            )
        return None  # pragma: no cover


class Statement:
    def __init__(
        self,
        name: str,
        match: Match | None = None,
        action: Action | None = None,
    ):
        self.name = name
        self.match = match
        self.action = action

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.name is not None:
            _rval[Y_NAME] = self.name
        if self.match is not None:
            _rval[Y_MATCH] = self.match.to_input()
        if self.action is not None:
            _rval[Y_ACTION] = self.action.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'Statement | None':
        if obj:
            _name = obj.get(Y_NAME)
            _match = Match.from_input(obj.get(Y_MATCH))
            _action = Action.from_input(obj.get(Y_ACTION))
            return Statement(
                name=_name,
                match=_match,
                action=_action,
            )
        return None  # pragma: no cover


class PolicySpec:
    def __init__(
        self,
        statement: list[Statement] | None = None,
        defaultAction: Action | None = None,
        configuredName: str | None = None,
    ):
        self.statement = statement
        self.defaultAction = defaultAction
        self.configuredName = configuredName

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.statement is not None:
            _rval[Y_STATEMENT] = [x.to_input() for x in self.statement]
        if self.defaultAction is not None:
            _rval[Y_DEFAULTACTION] = self.defaultAction.to_input()
        if self.configuredName is not None:
            _rval[Y_CONFIGUREDNAME] = self.configuredName
        return _rval

    @staticmethod
    def from_input(obj) -> 'PolicySpec | None':
        if obj:
            _statement = []
            if obj.get(Y_STATEMENT) is not None:
                for x in obj.get(Y_STATEMENT):
                    _statement.append(Statement.from_input(x))
            _defaultAction = Action.from_input(obj.get(Y_DEFAULTACTION))
            _configuredName = obj.get(Y_CONFIGUREDNAME)
            return PolicySpec(
                statement=_statement,
                defaultAction=_defaultAction,
                configuredName=_configuredName,
            )
        return None  # pragma: no cover


class PolicyStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'PolicyStatus | None':
        if obj:
            return PolicyStatus(
            )
        return None  # pragma: no cover


class Policy:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: PolicySpec | None = None,
        status: PolicyStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = POLICY_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'Policy | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = PolicySpec.from_input(obj.get(Y_SPEC, None))
            _status = PolicyStatus.from_input(obj.get(Y_STATUS))
            return Policy(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class PolicyList:
    def __init__(
        self,
        items: list[Policy],
        listMeta: object | None = None
    ):
        self.items = items
        self.listMeta = listMeta

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.items is not None:
            _rval[Y_ITEMS] = self.items
        if self.listMeta is not None:
            _rval[Y_METADATA] = self.listMeta
        return _rval

    @staticmethod
    def from_input(obj) -> 'PolicyList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return PolicyList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover
