#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
Y_CONFIGUREDNAME = 'configuredName'
Y_GROUP = 'group'
Y_DEFAULTBGPGROUP = 'defaultBGPGroup'
# Package objects (GVK Schemas)
BGPGROUPSTATE_SCHEMA = eda.Schema(group='protocols.eda.nokia.com', version='v1', kind='BGPGroupState')


class BGPGroupStateSpec:
    def __init__(
        self,
        group: str,
        defaultBGPGroup: bool,
        configuredName: str | None = None,
    ):
        self.group = group
        self.defaultBGPGroup = defaultBGPGroup
        self.configuredName = configuredName

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.group is not None:
            _rval[Y_GROUP] = self.group
        if self.defaultBGPGroup is not None:
            _rval[Y_DEFAULTBGPGROUP] = self.defaultBGPGroup
        if self.configuredName is not None:
            _rval[Y_CONFIGUREDNAME] = self.configuredName
        return _rval

    @staticmethod
    def from_input(obj) -> 'BGPGroupStateSpec | None':
        if obj:
            _group = obj.get(Y_GROUP)
            _defaultBGPGroup = obj.get(Y_DEFAULTBGPGROUP)
            _configuredName = obj.get(Y_CONFIGUREDNAME)
            return BGPGroupStateSpec(
                group=_group,
                defaultBGPGroup=_defaultBGPGroup,
                configuredName=_configuredName,
            )
        return None  # pragma: no cover


class BGPGroupStateStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'BGPGroupStateStatus | None':
        if obj:
            return BGPGroupStateStatus(
            )
        return None  # pragma: no cover


class BGPGroupState:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: BGPGroupStateSpec | None = None,
        status: BGPGroupStateStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = BGPGROUPSTATE_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'BGPGroupState | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = BGPGroupStateSpec.from_input(obj.get(Y_SPEC, None))
            _status = BGPGroupStateStatus.from_input(obj.get(Y_STATUS))
            return BGPGroupState(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class BGPGroupStateList:
    def __init__(
        self,
        items: list[BGPGroupState],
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
    def from_input(obj) -> 'BGPGroupStateList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return BGPGroupStateList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover
