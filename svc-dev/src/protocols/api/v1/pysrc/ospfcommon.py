#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *

ENUM_OSPFINTERFACECOMMONTYPE_POINTTOPOINT = 'PointToPoint'
ENUM_OSPFINTERFACECOMMONTYPE_BROADCAST = 'Broadcast'

ENUM_OSPFINSTANCECOMMONVERSION_V2 = 'v2'
ENUM_OSPFINSTANCECOMMONVERSION_V3 = 'v3'

ENUM_OSPFINSTANCECOMMONADDRESSFAMILY_IPV4_UNICAST = 'IPV4-UNICAST'
ENUM_OSPFINSTANCECOMMONADDRESSFAMILY_IPV6_UNICAST = 'IPV6-UNICAST'
Y_ENABLED = 'enabled'
Y_STRICTMODE = 'strictMode'
Y_STRICTMODEHOLDDOWNSEC = 'strictModeHoldDownSec'
Y_NEIGHBORID = 'neighborId'
Y_ADJACENCYSTATE = 'adjacencyState'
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
Y_NUMACTIVEINTERFACES = 'numActiveInterfaces'
Y_VERSION = 'version'
Y_ADDRESSFAMILY = 'addressFamily'
Y_MAXECMP = 'maxECMP'
Y_REFBWGBPS = 'refBwGbps'
Y_TIMERS = 'timers'
Y_MAXMETRIC = 'maxMetric'
Y_SPFTIMERS = 'spfTimers'
Y_LSATIMERS = 'lsaTimers'
Y_INITIALDELAYMS = 'initialDelayMs'
Y_HOLDINTERVALMS = 'holdIntervalMs'
Y_MAXDELAYMS = 'maxDelayMs'
Y_INCREMENTALSPFDELAYMS = 'incrementalSPFDelayMs'
Y_GENINITIALDELAYMS = 'genInitialDelayMs'
Y_GENHOLDINTERVALMS = 'genHoldIntervalMs'
Y_GENMAXDELAYMS = 'genMaxDelayMs'
Y_ARRIVALMS = 'arrivalMs'
Y_ACCUMULATEMS = 'accumulateMs'
Y_OVERLOAD = 'overload'
Y_ONBOOT = 'onBoot'


class LSATimers:
    def __init__(
        self,
        genInitialDelayMs: int | None = None,
        genHoldIntervalMs: int | None = None,
        genMaxDelayMs: int | None = None,
        arrivalMs: int | None = None,
        accumulateMs: int | None = None,
    ):
        self.genInitialDelayMs = genInitialDelayMs
        self.genHoldIntervalMs = genHoldIntervalMs
        self.genMaxDelayMs = genMaxDelayMs
        self.arrivalMs = arrivalMs
        self.accumulateMs = accumulateMs

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.genInitialDelayMs is not None:
            _rval[Y_GENINITIALDELAYMS] = self.genInitialDelayMs
        if self.genHoldIntervalMs is not None:
            _rval[Y_GENHOLDINTERVALMS] = self.genHoldIntervalMs
        if self.genMaxDelayMs is not None:
            _rval[Y_GENMAXDELAYMS] = self.genMaxDelayMs
        if self.arrivalMs is not None:
            _rval[Y_ARRIVALMS] = self.arrivalMs
        if self.accumulateMs is not None:
            _rval[Y_ACCUMULATEMS] = self.accumulateMs
        return _rval

    @staticmethod
    def from_input(obj) -> 'LSATimers | None':
        if obj:
            _genInitialDelayMs = obj.get(Y_GENINITIALDELAYMS)
            _genHoldIntervalMs = obj.get(Y_GENHOLDINTERVALMS)
            _genMaxDelayMs = obj.get(Y_GENMAXDELAYMS)
            _arrivalMs = obj.get(Y_ARRIVALMS)
            _accumulateMs = obj.get(Y_ACCUMULATEMS)
            return LSATimers(
                genInitialDelayMs=_genInitialDelayMs,
                genHoldIntervalMs=_genHoldIntervalMs,
                genMaxDelayMs=_genMaxDelayMs,
                arrivalMs=_arrivalMs,
                accumulateMs=_accumulateMs,
            )
        return None  # pragma: no cover


class OSPFAreaStatusCommon:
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
    def from_input(obj) -> 'OSPFAreaStatusCommon | None':
        if obj:
            _health = obj.get(Y_HEALTH)
            _healthScoreReason = obj.get(Y_HEALTHSCOREREASON)
            _lastChange = obj.get(Y_LASTCHANGE)
            _numActiveInterfaces = obj.get(Y_NUMACTIVEINTERFACES)
            _numNeighbors = obj.get(Y_NUMNEIGHBORS)
            return OSPFAreaStatusCommon(
                health=_health,
                healthScoreReason=_healthScoreReason,
                lastChange=_lastChange,
                numActiveInterfaces=_numActiveInterfaces,
                numNeighbors=_numNeighbors,
            )
        return None  # pragma: no cover


class OSPFMaxMetric:
    def __init__(
        self,
        overload: bool | None = None,
        onBoot: int | None = None,
    ):
        self.overload = overload
        self.onBoot = onBoot

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.overload is not None:
            _rval[Y_OVERLOAD] = self.overload
        if self.onBoot is not None:
            _rval[Y_ONBOOT] = self.onBoot
        return _rval

    @staticmethod
    def from_input(obj) -> 'OSPFMaxMetric | None':
        if obj:
            _overload = obj.get(Y_OVERLOAD)
            _onBoot = obj.get(Y_ONBOOT)
            return OSPFMaxMetric(
                overload=_overload,
                onBoot=_onBoot,
            )
        return None  # pragma: no cover


class OSPFSpfTimers:
    def __init__(
        self,
        initialDelayMs: int | None = None,
        holdIntervalMs: int | None = None,
        maxDelayMs: int | None = None,
        incrementalSPFDelayMs: int | None = None,
    ):
        self.initialDelayMs = initialDelayMs
        self.holdIntervalMs = holdIntervalMs
        self.maxDelayMs = maxDelayMs
        self.incrementalSPFDelayMs = incrementalSPFDelayMs

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.initialDelayMs is not None:
            _rval[Y_INITIALDELAYMS] = self.initialDelayMs
        if self.holdIntervalMs is not None:
            _rval[Y_HOLDINTERVALMS] = self.holdIntervalMs
        if self.maxDelayMs is not None:
            _rval[Y_MAXDELAYMS] = self.maxDelayMs
        if self.incrementalSPFDelayMs is not None:
            _rval[Y_INCREMENTALSPFDELAYMS] = self.incrementalSPFDelayMs
        return _rval

    @staticmethod
    def from_input(obj) -> 'OSPFSpfTimers | None':
        if obj:
            _initialDelayMs = obj.get(Y_INITIALDELAYMS)
            _holdIntervalMs = obj.get(Y_HOLDINTERVALMS)
            _maxDelayMs = obj.get(Y_MAXDELAYMS)
            _incrementalSPFDelayMs = obj.get(Y_INCREMENTALSPFDELAYMS)
            return OSPFSpfTimers(
                initialDelayMs=_initialDelayMs,
                holdIntervalMs=_holdIntervalMs,
                maxDelayMs=_maxDelayMs,
                incrementalSPFDelayMs=_incrementalSPFDelayMs,
            )
        return None  # pragma: no cover


class OSPFTimers:
    def __init__(
        self,
        spfTimers: OSPFSpfTimers | None = None,
        lsaTimers: LSATimers | None = None,
    ):
        self.spfTimers = spfTimers
        self.lsaTimers = lsaTimers

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.spfTimers is not None:
            _rval[Y_SPFTIMERS] = self.spfTimers.to_input()
        if self.lsaTimers is not None:
            _rval[Y_LSATIMERS] = self.lsaTimers.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'OSPFTimers | None':
        if obj:
            _spfTimers = OSPFSpfTimers.from_input(obj.get(Y_SPFTIMERS))
            _lsaTimers = LSATimers.from_input(obj.get(Y_LSATIMERS))
            return OSPFTimers(
                spfTimers=_spfTimers,
                lsaTimers=_lsaTimers,
            )
        return None  # pragma: no cover


class OSPFInstanceCommon:
    def __init__(
        self,
        enabled: bool,
        version: str | None = None,
        addressFamily: str | None = None,
        maxECMP: int | None = None,
        refBwGbps: int | None = None,
        timers: OSPFTimers | None = None,
        maxMetric: OSPFMaxMetric | None = None,
    ):
        self.enabled = enabled
        self.version = version
        self.addressFamily = addressFamily
        self.maxECMP = maxECMP
        self.refBwGbps = refBwGbps
        self.timers = timers
        self.maxMetric = maxMetric

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.enabled is not None:
            _rval[Y_ENABLED] = self.enabled
        if self.version is not None:
            _rval[Y_VERSION] = self.version
        if self.addressFamily is not None:
            _rval[Y_ADDRESSFAMILY] = self.addressFamily
        if self.maxECMP is not None:
            _rval[Y_MAXECMP] = self.maxECMP
        if self.refBwGbps is not None:
            _rval[Y_REFBWGBPS] = self.refBwGbps
        if self.timers is not None:
            _rval[Y_TIMERS] = self.timers.to_input()
        if self.maxMetric is not None:
            _rval[Y_MAXMETRIC] = self.maxMetric.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'OSPFInstanceCommon | None':
        if obj:
            _enabled = obj.get(Y_ENABLED, False)
            _version = obj.get(Y_VERSION)
            _addressFamily = obj.get(Y_ADDRESSFAMILY)
            _maxECMP = obj.get(Y_MAXECMP)
            _refBwGbps = obj.get(Y_REFBWGBPS)
            _timers = OSPFTimers.from_input(obj.get(Y_TIMERS))
            _maxMetric = OSPFMaxMetric.from_input(obj.get(Y_MAXMETRIC))
            return OSPFInstanceCommon(
                enabled=_enabled,
                version=_version,
                addressFamily=_addressFamily,
                maxECMP=_maxECMP,
                refBwGbps=_refBwGbps,
                timers=_timers,
                maxMetric=_maxMetric,
            )
        return None  # pragma: no cover


class OSPFInstanceStatusCommon:
    def __init__(
        self,
        health: int | None = None,
        healthScoreReason: str | None = None,
        operationalState: str | None = None,
        lastChange: str | None = None,
    ):
        self.health = health
        self.healthScoreReason = healthScoreReason
        self.operationalState = operationalState
        self.lastChange = lastChange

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
        return _rval

    @staticmethod
    def from_input(obj) -> 'OSPFInstanceStatusCommon | None':
        if obj:
            _health = obj.get(Y_HEALTH)
            _healthScoreReason = obj.get(Y_HEALTHSCOREREASON)
            _operationalState = obj.get(Y_OPERATIONALSTATE)
            _lastChange = obj.get(Y_LASTCHANGE)
            return OSPFInstanceStatusCommon(
                health=_health,
                healthScoreReason=_healthScoreReason,
                operationalState=_operationalState,
                lastChange=_lastChange,
            )
        return None  # pragma: no cover


class OspfBFD:
    def __init__(
        self,
        enabled: bool,
        strictMode: bool | None = None,
        strictModeHoldDownSec: int | None = None,
    ):
        self.enabled = enabled
        self.strictMode = strictMode
        self.strictModeHoldDownSec = strictModeHoldDownSec

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.enabled is not None:
            _rval[Y_ENABLED] = self.enabled
        if self.strictMode is not None:
            _rval[Y_STRICTMODE] = self.strictMode
        if self.strictModeHoldDownSec is not None:
            _rval[Y_STRICTMODEHOLDDOWNSEC] = self.strictModeHoldDownSec
        return _rval

    @staticmethod
    def from_input(obj) -> 'OspfBFD | None':
        if obj:
            _enabled = obj.get(Y_ENABLED, False)
            _strictMode = obj.get(Y_STRICTMODE)
            _strictModeHoldDownSec = obj.get(Y_STRICTMODEHOLDDOWNSEC)
            return OspfBFD(
                enabled=_enabled,
                strictMode=_strictMode,
                strictModeHoldDownSec=_strictModeHoldDownSec,
            )
        return None  # pragma: no cover


class OSPFInterfaceCommon:
    def __init__(
        self,
        type: str | None = None,
        ospfBFD: OspfBFD | None = None,
        passive: bool | None = None,
        metric: int | None = None,
        mtu: int | None = None,
        helloIntervalSec: int | None = None,
        deadIntervalSec: int | None = None,
    ):
        self.type = type
        self.ospfBFD = ospfBFD
        self.passive = passive
        self.metric = metric
        self.mtu = mtu
        self.helloIntervalSec = helloIntervalSec
        self.deadIntervalSec = deadIntervalSec

    def to_input(self):  # pragma: no cover
        _rval = {}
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
    def from_input(obj) -> 'OSPFInterfaceCommon | None':
        if obj:
            _type = obj.get(Y_TYPE, "PointToPoint")
            _ospfBFD = OspfBFD.from_input(obj.get(Y_OSPFBFD))
            _passive = obj.get(Y_PASSIVE)
            _metric = obj.get(Y_METRIC)
            _mtu = obj.get(Y_MTU)
            _helloIntervalSec = obj.get(Y_HELLOINTERVALSEC)
            _deadIntervalSec = obj.get(Y_DEADINTERVALSEC)
            return OSPFInterfaceCommon(
                type=_type,
                ospfBFD=_ospfBFD,
                passive=_passive,
                metric=_metric,
                mtu=_mtu,
                helloIntervalSec=_helloIntervalSec,
                deadIntervalSec=_deadIntervalSec,
            )
        return None  # pragma: no cover


class OSPFNeighborStatus:
    def __init__(
        self,
        neighborId: str | None = None,
        adjacencyState: str | None = None,
    ):
        self.neighborId = neighborId
        self.adjacencyState = adjacencyState

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.neighborId is not None:
            _rval[Y_NEIGHBORID] = self.neighborId
        if self.adjacencyState is not None:
            _rval[Y_ADJACENCYSTATE] = self.adjacencyState
        return _rval

    @staticmethod
    def from_input(obj) -> 'OSPFNeighborStatus | None':
        if obj:
            _neighborId = obj.get(Y_NEIGHBORID)
            _adjacencyState = obj.get(Y_ADJACENCYSTATE)
            return OSPFNeighborStatus(
                neighborId=_neighborId,
                adjacencyState=_adjacencyState,
            )
        return None  # pragma: no cover


class OSPFInterfaceStatusCommon:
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
    def from_input(obj) -> 'OSPFInterfaceStatusCommon | None':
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
            return OSPFInterfaceStatusCommon(
                health=_health,
                healthScoreReason=_healthScoreReason,
                operationalState=_operationalState,
                lastChange=_lastChange,
                numNeighbors=_numNeighbors,
                neighbors=_neighbors,
            )
        return None  # pragma: no cover
