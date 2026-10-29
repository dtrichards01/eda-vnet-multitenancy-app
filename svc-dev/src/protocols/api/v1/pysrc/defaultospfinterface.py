#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
from .ospfcommon import OSPFNeighborStatus, OspfBFD

ENUM_DEFAULTOSPFINTERFACESPECINTERFACEKIND_DEFAULTINTERFACE = 'DEFAULTINTERFACE'
ENUM_DEFAULTOSPFINTERFACESPECINTERFACEKIND_SYSTEMINTERFACE = 'SYSTEMINTERFACE'

ENUM_DEFAULTOSPFINTERFACESPECTYPE_POINTTOPOINT = 'PointToPoint'
ENUM_DEFAULTOSPFINTERFACESPECTYPE_BROADCAST = 'Broadcast'
Y_INTERFACEKIND = 'interfaceKind'
Y_INTERFACE = 'interface'
Y_DEFAULTOSPFAREA = 'defaultOSPFArea'
Y_DEFAULTOSPFINSTANCE = 'defaultOSPFInstance'
Y_TYPE = 'type'
Y_OSPFBFD = 'ospfBFD'
Y_PASSIVE = 'passive'
Y_METRIC = 'metric'
Y_MTU = 'mtu'
Y_HELLOINTERVALSEC = 'helloIntervalSec'
Y_DEADINTERVALSEC = 'deadIntervalSec'
Y_HEALTH = 'health'
Y_HEALTHSCOREREASON = 'healthScoreReason'
Y_OPERATIONALSTATE = 'operationalState'
Y_LASTCHANGE = 'lastChange'
Y_NUMNEIGHBORS = 'numNeighbors'
Y_NEIGHBORS = 'neighbors'
# Package objects (GVK Schemas)
DEFAULTOSPFINTERFACE_SCHEMA = eda.Schema(group='protocols.eda.nokia.com', version='v1', kind='DefaultOSPFInterface')


class DefaultOSPFInterfaceSpec:
    def __init__(
        self,
        interfaceKind: str,
        interface: str,
        defaultOSPFArea: str,
        defaultOSPFInstance: str,
        type: str | None = None,
        ospfBFD: OspfBFD | None = None,
        passive: bool | None = None,
        metric: int | None = None,
        mtu: int | None = None,
        helloIntervalSec: int | None = None,
        deadIntervalSec: int | None = None,
    ):
        self.interfaceKind = interfaceKind
        self.interface = interface
        self.defaultOSPFArea = defaultOSPFArea
        self.defaultOSPFInstance = defaultOSPFInstance
        self.type = type
        self.ospfBFD = ospfBFD
        self.passive = passive
        self.metric = metric
        self.mtu = mtu
        self.helloIntervalSec = helloIntervalSec
        self.deadIntervalSec = deadIntervalSec

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.interfaceKind is not None:
            _rval[Y_INTERFACEKIND] = self.interfaceKind
        if self.interface is not None:
            _rval[Y_INTERFACE] = self.interface
        if self.defaultOSPFArea is not None:
            _rval[Y_DEFAULTOSPFAREA] = self.defaultOSPFArea
        if self.defaultOSPFInstance is not None:
            _rval[Y_DEFAULTOSPFINSTANCE] = self.defaultOSPFInstance
        if self.type is not None:
            _rval[Y_TYPE] = self.type
        if self.ospfBFD is not None:
            _rval[Y_OSPFBFD] = self.ospfBFD.to_input()
        if self.passive is not None:
            _rval[Y_PASSIVE] = self.passive
        if self.metric is not None:
            _rval[Y_METRIC] = self.metric
        if self.mtu is not None:
            _rval[Y_MTU] = self.mtu
        if self.helloIntervalSec is not None:
            _rval[Y_HELLOINTERVALSEC] = self.helloIntervalSec
        if self.deadIntervalSec is not None:
            _rval[Y_DEADINTERVALSEC] = self.deadIntervalSec
        return _rval

    @staticmethod
    def from_input(obj) -> 'DefaultOSPFInterfaceSpec | None':
        if obj:
            _interfaceKind = obj.get(Y_INTERFACEKIND, "DEFAULTINTERFACE")
            _interface = obj.get(Y_INTERFACE)
            _defaultOSPFArea = obj.get(Y_DEFAULTOSPFAREA)
            _defaultOSPFInstance = obj.get(Y_DEFAULTOSPFINSTANCE)
            _type = obj.get(Y_TYPE, "PointToPoint")
            _ospfBFD = OspfBFD.from_input(obj.get(Y_OSPFBFD))
            _passive = obj.get(Y_PASSIVE)
            _metric = obj.get(Y_METRIC)
            _mtu = obj.get(Y_MTU)
            _helloIntervalSec = obj.get(Y_HELLOINTERVALSEC)
            _deadIntervalSec = obj.get(Y_DEADINTERVALSEC)
            return DefaultOSPFInterfaceSpec(
                interfaceKind=_interfaceKind,
                interface=_interface,
                defaultOSPFArea=_defaultOSPFArea,
                defaultOSPFInstance=_defaultOSPFInstance,
                type=_type,
                ospfBFD=_ospfBFD,
                passive=_passive,
                metric=_metric,
                mtu=_mtu,
                helloIntervalSec=_helloIntervalSec,
                deadIntervalSec=_deadIntervalSec,
            )
        return None  # pragma: no cover


class DefaultOSPFInterfaceStatus:
    def __init__(
        self,
        health: int | None = None,
        healthScoreReason: str | None = None,
        operationalState: str | None = None,
        lastChange: str | None = None,
        numNeighbors: int | None = None,
        neighbors: list[OSPFNeighborStatus] | None = None,
    ):
        self.health = health
        self.healthScoreReason = healthScoreReason
        self.operationalState = operationalState
        self.lastChange = lastChange
        self.numNeighbors = numNeighbors
        self.neighbors = neighbors

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.health is not None:
            _rval[Y_HEALTH] = self.health
        if self.healthScoreReason is not None:
            _rval[Y_HEALTHSCOREREASON] = self.healthScoreReason
        if self.operationalState is not None:
            _rval[Y_OPERATIONALSTATE] = self.operationalState
        if self.lastChange is not None:
            _rval[Y_LASTCHANGE] = self.lastChange
        if self.numNeighbors is not None:
            _rval[Y_NUMNEIGHBORS] = self.numNeighbors
        if self.neighbors is not None:
            _rval[Y_NEIGHBORS] = [x.to_input() for x in self.neighbors]
        return _rval

    @staticmethod
    def from_input(obj) -> 'DefaultOSPFInterfaceStatus | None':
        if obj:
            _health = obj.get(Y_HEALTH)
            _healthScoreReason = obj.get(Y_HEALTHSCOREREASON)
            _operationalState = obj.get(Y_OPERATIONALSTATE)
            _lastChange = obj.get(Y_LASTCHANGE)
            _numNeighbors = obj.get(Y_NUMNEIGHBORS)
            _neighbors = []
            if obj.get(Y_NEIGHBORS) is not None:
                for x in obj.get(Y_NEIGHBORS):
                    _neighbors.append(OSPFNeighborStatus.from_input(x))
            return DefaultOSPFInterfaceStatus(
                health=_health,
                healthScoreReason=_healthScoreReason,
                operationalState=_operationalState,
                lastChange=_lastChange,
                numNeighbors=_numNeighbors,
                neighbors=_neighbors,
            )
        return None  # pragma: no cover


class DefaultOSPFInterface:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: DefaultOSPFInterfaceSpec | None = None,
        status: DefaultOSPFInterfaceStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = DEFAULTOSPFINTERFACE_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'DefaultOSPFInterface | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = DefaultOSPFInterfaceSpec.from_input(obj.get(Y_SPEC, None))
            _status = DefaultOSPFInterfaceStatus.from_input(obj.get(Y_STATUS))
            return DefaultOSPFInterface(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class DefaultOSPFInterfaceList:
    def __init__(
        self,
        items: list[DefaultOSPFInterface],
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
    def from_input(obj) -> 'DefaultOSPFInterfaceList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return DefaultOSPFInterfaceList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover
