#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
Y_AREAID = 'areaId'
Y_DEFAULTOSPFAREA = 'defaultOSPFArea'
# Package objects (GVK Schemas)
OSPFAREASTATE_SCHEMA = eda.Schema(group='protocols.eda.nokia.com', version='v1', kind='OSPFAreaState')


class OSPFAreaStateSpec:
    def __init__(
        self,
        areaId: str,
        defaultOSPFArea: bool,
    ):
        self.areaId = areaId
        self.defaultOSPFArea = defaultOSPFArea

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.areaId is not None:
            _rval[Y_AREAID] = self.areaId
        if self.defaultOSPFArea is not None:
            _rval[Y_DEFAULTOSPFAREA] = self.defaultOSPFArea
        return _rval

    @staticmethod
    def from_input(obj) -> 'OSPFAreaStateSpec | None':
        if obj:
            _areaId = obj.get(Y_AREAID)
            _defaultOSPFArea = obj.get(Y_DEFAULTOSPFAREA)
            return OSPFAreaStateSpec(
                areaId=_areaId,
                defaultOSPFArea=_defaultOSPFArea,
            )
        return None  # pragma: no cover


class OSPFAreaStateStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'OSPFAreaStateStatus | None':
        if obj:
            return OSPFAreaStateStatus(
            )
        return None  # pragma: no cover


class OSPFAreaState:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: OSPFAreaStateSpec | None = None,
        status: OSPFAreaStateStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = OSPFAREASTATE_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'OSPFAreaState | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = OSPFAreaStateSpec.from_input(obj.get(Y_SPEC, None))
            _status = OSPFAreaStateStatus.from_input(obj.get(Y_STATUS))
            return OSPFAreaState(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class OSPFAreaStateList:
    def __init__(
        self,
        items: list[OSPFAreaState],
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
    def from_input(obj) -> 'OSPFAreaStateList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return OSPFAreaStateList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover
