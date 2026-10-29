#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *

ENUM_COMMUNITYSETSPECMATCHSETOPTIONS_ALL = 'All'
ENUM_COMMUNITYSETSPECMATCHSETOPTIONS_ANY = 'Any'
ENUM_COMMUNITYSETSPECMATCHSETOPTIONS_INVERT = 'Invert'
Y_CONFIGUREDNAME = 'configuredName'
Y_MEMBERS = 'members'
Y_EXPRESSIONMATCH = 'expressionMatch'
Y_MATCHSETOPTIONS = 'matchSetOptions'
# Package objects (GVK Schemas)
COMMUNITYSET_SCHEMA = eda.Schema(group='routingpolicies.eda.nokia.com', version='v1alpha1', kind='CommunitySet')


class CommunitySetSpec:
    def __init__(
        self,
        configuredName: str | None = None,
        members: list[str] | None = None,
        expressionMatch: str | None = None,
        matchSetOptions: str | None = None,
    ):
        self.configuredName = configuredName
        self.members = members
        self.expressionMatch = expressionMatch
        self.matchSetOptions = matchSetOptions

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.configuredName is not None:
            _rval[Y_CONFIGUREDNAME] = self.configuredName
        if self.members is not None:
            _rval[Y_MEMBERS] = self.members
        if self.expressionMatch is not None:
            _rval[Y_EXPRESSIONMATCH] = self.expressionMatch
        if self.matchSetOptions is not None:
            _rval[Y_MATCHSETOPTIONS] = self.matchSetOptions
        return _rval

    @staticmethod
    def from_input(obj) -> 'CommunitySetSpec | None':
        if obj:
            _configuredName = obj.get(Y_CONFIGUREDNAME)
            _members = obj.get(Y_MEMBERS)
            _expressionMatch = obj.get(Y_EXPRESSIONMATCH)
            _matchSetOptions = obj.get(Y_MATCHSETOPTIONS)
            return CommunitySetSpec(
                configuredName=_configuredName,
                members=_members,
                expressionMatch=_expressionMatch,
                matchSetOptions=_matchSetOptions,
            )
        return None  # pragma: no cover


class CommunitySetStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'CommunitySetStatus | None':
        if obj:
            return CommunitySetStatus(
            )
        return None  # pragma: no cover


class CommunitySet:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: CommunitySetSpec | None = None,
        status: CommunitySetStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = COMMUNITYSET_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'CommunitySet | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = CommunitySetSpec.from_input(obj.get(Y_SPEC, None))
            _status = CommunitySetStatus.from_input(obj.get(Y_STATUS))
            return CommunitySet(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class CommunitySetList:
    def __init__(
        self,
        items: list[CommunitySet],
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
    def from_input(obj) -> 'CommunitySetList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return CommunitySetList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover
