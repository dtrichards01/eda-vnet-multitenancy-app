#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
from .staticroutecommon import NexthopGroup
Y_CONFIGUREDNAME = 'configuredName'
Y_PREFIXES = 'prefixes'
Y_PREFERENCE = 'preference'
Y_DEFAULTROUTER = 'defaultRouter'
Y_NEXTHOPGROUP = 'nexthopGroup'
Y_HEALTH = 'health'
Y_HEALTHSCOREREASON = 'healthScoreReason'
Y_OPERATIONALSTATE = 'operationalState'
Y_LASTCHANGE = 'lastChange'
# Package objects (GVK Schemas)
DEFAULTSTATICROUTE_SCHEMA = eda.Schema(group='protocols.eda.nokia.com', version='v1', kind='DefaultStaticRoute')


class DefaultStaticRouteSpec:
    def __init__(
        self,
        prefixes: list[str],
        defaultRouter: str,
        nexthopGroup: NexthopGroup,
        configuredName: str | None = None,
        preference: int | None = None,
    ):
        self.prefixes = prefixes
        self.defaultRouter = defaultRouter
        self.nexthopGroup = nexthopGroup
        self.configuredName = configuredName
        self.preference = preference

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.prefixes is not None:
            _rval[Y_PREFIXES] = self.prefixes
        if self.defaultRouter is not None:
            _rval[Y_DEFAULTROUTER] = self.defaultRouter
        if self.nexthopGroup is not None:
            _rval[Y_NEXTHOPGROUP] = self.nexthopGroup.to_input()
        if self.configuredName is not None:
            _rval[Y_CONFIGUREDNAME] = self.configuredName
        if self.preference is not None:
            _rval[Y_PREFERENCE] = self.preference
        return _rval

    @staticmethod
    def from_input(obj) -> 'DefaultStaticRouteSpec | None':
        if obj:
            _prefixes = obj.get(Y_PREFIXES)
            _defaultRouter = obj.get(Y_DEFAULTROUTER)
            _nexthopGroup = NexthopGroup.from_input(obj.get(Y_NEXTHOPGROUP))
            _configuredName = obj.get(Y_CONFIGUREDNAME)
            _preference = obj.get(Y_PREFERENCE)
            return DefaultStaticRouteSpec(
                prefixes=_prefixes,
                defaultRouter=_defaultRouter,
                nexthopGroup=_nexthopGroup,
                configuredName=_configuredName,
                preference=_preference,
            )
        return None  # pragma: no cover


class DefaultStaticRouteStatus:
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
    def from_input(obj) -> 'DefaultStaticRouteStatus | None':
        if obj:
            _health = obj.get(Y_HEALTH)
            _healthScoreReason = obj.get(Y_HEALTHSCOREREASON)
            _operationalState = obj.get(Y_OPERATIONALSTATE)
            _lastChange = obj.get(Y_LASTCHANGE)
            return DefaultStaticRouteStatus(
                health=_health,
                healthScoreReason=_healthScoreReason,
                operationalState=_operationalState,
                lastChange=_lastChange,
            )
        return None  # pragma: no cover


class DefaultStaticRoute:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: DefaultStaticRouteSpec | None = None,
        status: DefaultStaticRouteStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = DEFAULTSTATICROUTE_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'DefaultStaticRoute | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = DefaultStaticRouteSpec.from_input(obj.get(Y_SPEC, None))
            _status = DefaultStaticRouteStatus.from_input(obj.get(Y_STATUS))
            return DefaultStaticRoute(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class DefaultStaticRouteList:
    def __init__(
        self,
        items: list[DefaultStaticRoute],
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
    def from_input(obj) -> 'DefaultStaticRouteList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return DefaultStaticRouteList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover
