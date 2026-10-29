#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
Y_PREFIX = 'prefix'
Y_CONFIGUREDNAME = 'configuredName'
Y_STARTRANGE = 'startRange'
Y_ENDRANGE = 'endRange'
Y_EXACT = 'exact'
# Package objects (GVK Schemas)
PREFIXSET_SCHEMA = eda.Schema(group='routingpolicies.eda.nokia.com', version='v1alpha1', kind='PrefixSet')


class Prefix:
    def __init__(
        self,
        prefix: str,
        startRange: int | None = None,
        endRange: int | None = None,
        exact: bool | None = None,
    ):
        self.prefix = prefix
        self.startRange = startRange
        self.endRange = endRange
        self.exact = exact

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.prefix is not None:
            _rval[Y_PREFIX] = self.prefix
        if self.startRange is not None:
            _rval[Y_STARTRANGE] = self.startRange
        if self.endRange is not None:
            _rval[Y_ENDRANGE] = self.endRange
        if self.exact is not None:
            _rval[Y_EXACT] = self.exact
        return _rval

    @staticmethod
    def from_input(obj) -> 'Prefix | None':
        if obj:
            _prefix = obj.get(Y_PREFIX)
            _startRange = obj.get(Y_STARTRANGE)
            _endRange = obj.get(Y_ENDRANGE)
            _exact = obj.get(Y_EXACT)
            return Prefix(
                prefix=_prefix,
                startRange=_startRange,
                endRange=_endRange,
                exact=_exact,
            )
        return None  # pragma: no cover


class PrefixSetSpec:
    def __init__(
        self,
        prefix: list[Prefix],
        configuredName: str | None = None,
    ):
        self.prefix = prefix
        self.configuredName = configuredName

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.prefix is not None:
            _rval[Y_PREFIX] = [x.to_input() for x in self.prefix]
        if self.configuredName is not None:
            _rval[Y_CONFIGUREDNAME] = self.configuredName
        return _rval

    @staticmethod
    def from_input(obj) -> 'PrefixSetSpec | None':
        if obj:
            _prefix = []
            if obj.get(Y_PREFIX) is not None:
                for x in obj.get(Y_PREFIX):
                    _prefix.append(Prefix.from_input(x))
            _configuredName = obj.get(Y_CONFIGUREDNAME)
            return PrefixSetSpec(
                prefix=_prefix,
                configuredName=_configuredName,
            )
        return None  # pragma: no cover


class PrefixSetStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'PrefixSetStatus | None':
        if obj:
            return PrefixSetStatus(
            )
        return None  # pragma: no cover


class PrefixSet:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: PrefixSetSpec | None = None,
        status: PrefixSetStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = PREFIXSET_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'PrefixSet | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = PrefixSetSpec.from_input(obj.get(Y_SPEC, None))
            _status = PrefixSetStatus.from_input(obj.get(Y_STATUS))
            return PrefixSet(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class PrefixSetList:
    def __init__(
        self,
        items: list[PrefixSet],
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
    def from_input(obj) -> 'PrefixSetList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return PrefixSetList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover
