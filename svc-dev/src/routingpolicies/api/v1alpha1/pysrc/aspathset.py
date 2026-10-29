#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *

ENUM_ASPATHSETSPECREGEXMODE_ASN = 'ASN'
ENUM_ASPATHSETSPECREGEXMODE_CHARACTER = 'Character'
Y_MEMBERS = 'members'
Y_REGEXMODE = 'regexMode'
# Package objects (GVK Schemas)
ASPATHSET_SCHEMA = eda.Schema(group='routingpolicies.eda.nokia.com', version='v1alpha1', kind='ASPathSet')


class ASPathSetSpec:
    def __init__(
        self,
        members: list[str] | None = None,
        regexMode: str | None = None,
    ):
        self.members = members
        self.regexMode = regexMode

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.members is not None:
            _rval[Y_MEMBERS] = self.members
        if self.regexMode is not None:
            _rval[Y_REGEXMODE] = self.regexMode
        return _rval

    @staticmethod
    def from_input(obj) -> 'ASPathSetSpec | None':
        if obj:
            _members = obj.get(Y_MEMBERS)
            _regexMode = obj.get(Y_REGEXMODE)
            return ASPathSetSpec(
                members=_members,
                regexMode=_regexMode,
            )
        return None  # pragma: no cover


class ASPathSetStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'ASPathSetStatus | None':
        if obj:
            return ASPathSetStatus(
            )
        return None  # pragma: no cover


class ASPathSet:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: ASPathSetSpec | None = None,
        status: ASPathSetStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = ASPATHSET_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'ASPathSet | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = ASPathSetSpec.from_input(obj.get(Y_SPEC, None))
            _status = ASPathSetStatus.from_input(obj.get(Y_STATUS))
            return ASPathSet(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class ASPathSetList:
    def __init__(
        self,
        items: list[ASPathSet],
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
    def from_input(obj) -> 'ASPathSetList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return ASPathSetList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover
