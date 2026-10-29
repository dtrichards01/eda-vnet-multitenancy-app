#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *

ENUM_OSPFAREASPECAREATYPE_NORMAL = 'Normal'
ENUM_OSPFAREASPECAREATYPE_STUB = 'Stub'
ENUM_OSPFAREASPECAREATYPE_NSSA = 'NSSA'
Y_AREAID = 'areaId'
Y_AREATYPE = 'areaType'
Y_HEALTH = 'health'
Y_HEALTHSCOREREASON = 'healthScoreReason'
Y_LASTCHANGE = 'lastChange'
Y_NUMACTIVEINTERFACES = 'numActiveInterfaces'
Y_NUMNEIGHBORS = 'numNeighbors'
# Package objects (GVK Schemas)
OSPFAREA_SCHEMA = eda.Schema(group='protocols.eda.nokia.com', version='v1', kind='OSPFArea')


class OSPFAreaSpec:
    def __init__(
        self,
        areaId: str | None = None,
        areaType: str | None = None,
    ):
        self.areaId = areaId
        self.areaType = areaType

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.areaId is not None:
            _rval[Y_AREAID] = self.areaId
        if self.areaType is not None:
            _rval[Y_AREATYPE] = self.areaType
        return _rval

    @staticmethod
    def from_input(obj) -> 'OSPFAreaSpec | None':
        if obj:
            _areaId = obj.get(Y_AREAID, "0.0.0.0")
            _areaType = obj.get(Y_AREATYPE, "Normal")
            return OSPFAreaSpec(
                areaId=_areaId,
                areaType=_areaType,
            )
        return None  # pragma: no cover


class OSPFAreaStatus:
    def __init__(
        self,
        health: int | None = None,
        healthScoreReason: str | None = None,
        lastChange: str | None = None,
        numActiveInterfaces: int | None = None,
        numNeighbors: int | None = None,
    ):
        self.health = health
        self.healthScoreReason = healthScoreReason
        self.lastChange = lastChange
        self.numActiveInterfaces = numActiveInterfaces
        self.numNeighbors = numNeighbors

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.health is not None:
            _rval[Y_HEALTH] = self.health
        if self.healthScoreReason is not None:
            _rval[Y_HEALTHSCOREREASON] = self.healthScoreReason
        if self.lastChange is not None:
            _rval[Y_LASTCHANGE] = self.lastChange
        if self.numActiveInterfaces is not None:
            _rval[Y_NUMACTIVEINTERFACES] = self.numActiveInterfaces
        if self.numNeighbors is not None:
            _rval[Y_NUMNEIGHBORS] = self.numNeighbors
        return _rval

    @staticmethod
    def from_input(obj) -> 'OSPFAreaStatus | None':
        if obj:
            _health = obj.get(Y_HEALTH)
            _healthScoreReason = obj.get(Y_HEALTHSCOREREASON)
            _lastChange = obj.get(Y_LASTCHANGE)
            _numActiveInterfaces = obj.get(Y_NUMACTIVEINTERFACES)
            _numNeighbors = obj.get(Y_NUMNEIGHBORS)
            return OSPFAreaStatus(
                health=_health,
                healthScoreReason=_healthScoreReason,
                lastChange=_lastChange,
                numActiveInterfaces=_numActiveInterfaces,
                numNeighbors=_numNeighbors,
            )
        return None  # pragma: no cover


class OSPFArea:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: OSPFAreaSpec | None = None,
        status: OSPFAreaStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = OSPFAREA_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'OSPFArea | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = OSPFAreaSpec.from_input(obj.get(Y_SPEC, None))
            _status = OSPFAreaStatus.from_input(obj.get(Y_STATUS))
            return OSPFArea(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class OSPFAreaList:
    def __init__(
        self,
        items: list[OSPFArea],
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
    def from_input(obj) -> 'OSPFAreaList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return OSPFAreaList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover
