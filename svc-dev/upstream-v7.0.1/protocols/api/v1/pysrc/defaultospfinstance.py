#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
from .ospfcommon import OSPFMaxMetric, OSPFTimers

ENUM_DEFAULTOSPFINSTANCESPECVERSION_V2 = 'v2'
ENUM_DEFAULTOSPFINSTANCESPECVERSION_V3 = 'v3'

ENUM_DEFAULTOSPFINSTANCESPECADDRESSFAMILY_IPV4_UNICAST = 'IPV4-UNICAST'
ENUM_DEFAULTOSPFINSTANCESPECADDRESSFAMILY_IPV6_UNICAST = 'IPV6-UNICAST'
Y_ENABLED = 'enabled'
Y_VERSION = 'version'
Y_ADDRESSFAMILY = 'addressFamily'
Y_MAXECMP = 'maxECMP'
Y_REFBWGBPS = 'refBwGbps'
Y_TIMERS = 'timers'
Y_MAXMETRIC = 'maxMetric'
Y_HEALTH = 'health'
Y_HEALTHSCOREREASON = 'healthScoreReason'
Y_OPERATIONALSTATE = 'operationalState'
Y_LASTCHANGE = 'lastChange'
# Package objects (GVK Schemas)
DEFAULTOSPFINSTANCE_SCHEMA = eda.Schema(group='protocols.eda.nokia.com', version='v1', kind='DefaultOSPFInstance')


class DefaultOSPFInstanceSpec:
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
    def from_input(obj) -> 'DefaultOSPFInstanceSpec | None':
        if obj:
            _enabled = obj.get(Y_ENABLED, False)
            _version = obj.get(Y_VERSION)
            _addressFamily = obj.get(Y_ADDRESSFAMILY)
            _maxECMP = obj.get(Y_MAXECMP)
            _refBwGbps = obj.get(Y_REFBWGBPS)
            _timers = OSPFTimers.from_input(obj.get(Y_TIMERS))
            _maxMetric = OSPFMaxMetric.from_input(obj.get(Y_MAXMETRIC))
            return DefaultOSPFInstanceSpec(
                enabled=_enabled,
                version=_version,
                addressFamily=_addressFamily,
                maxECMP=_maxECMP,
                refBwGbps=_refBwGbps,
                timers=_timers,
                maxMetric=_maxMetric,
            )
        return None  # pragma: no cover


class DefaultOSPFInstanceStatus:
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
    def from_input(obj) -> 'DefaultOSPFInstanceStatus | None':
        if obj:
            _health = obj.get(Y_HEALTH)
            _healthScoreReason = obj.get(Y_HEALTHSCOREREASON)
            _operationalState = obj.get(Y_OPERATIONALSTATE)
            _lastChange = obj.get(Y_LASTCHANGE)
            return DefaultOSPFInstanceStatus(
                health=_health,
                healthScoreReason=_healthScoreReason,
                operationalState=_operationalState,
                lastChange=_lastChange,
            )
        return None  # pragma: no cover


class DefaultOSPFInstance:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: DefaultOSPFInstanceSpec | None = None,
        status: DefaultOSPFInstanceStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = DEFAULTOSPFINSTANCE_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'DefaultOSPFInstance | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = DefaultOSPFInstanceSpec.from_input(obj.get(Y_SPEC, None))
            _status = DefaultOSPFInstanceStatus.from_input(obj.get(Y_STATUS))
            return DefaultOSPFInstance(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class DefaultOSPFInstanceList:
    def __init__(
        self,
        items: list[DefaultOSPFInstance],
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
    def from_input(obj) -> 'DefaultOSPFInstanceList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return DefaultOSPFInstanceList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover
