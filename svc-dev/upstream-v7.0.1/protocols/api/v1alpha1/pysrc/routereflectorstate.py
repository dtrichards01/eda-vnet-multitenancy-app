#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
Y_DEFAULTROUTEREFLECTOR = 'defaultRouteReflector'
Y_ROUTEREFLECTORBGPPEERS = 'routeReflectorBGPPeers'
# Package objects (GVK Schemas)
ROUTEREFLECTORSTATE_SCHEMA = eda.Schema(group='protocols.eda.nokia.com', version='v1alpha1', kind='RouteReflectorState')


class RouteReflectorStateSpec:
    def __init__(
        self,
        defaultRouteReflector: bool | None = None,
        routeReflectorBGPPeers: list[str] | None = None,
    ):
        self.defaultRouteReflector = defaultRouteReflector
        self.routeReflectorBGPPeers = routeReflectorBGPPeers

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.defaultRouteReflector is not None:
            _rval[Y_DEFAULTROUTEREFLECTOR] = self.defaultRouteReflector
        if self.routeReflectorBGPPeers is not None:
            _rval[Y_ROUTEREFLECTORBGPPEERS] = self.routeReflectorBGPPeers
        return _rval

    @staticmethod
    def from_input(obj) -> 'RouteReflectorStateSpec | None':
        if obj:
            _defaultRouteReflector = obj.get(Y_DEFAULTROUTEREFLECTOR)
            _routeReflectorBGPPeers = obj.get(Y_ROUTEREFLECTORBGPPEERS)
            return RouteReflectorStateSpec(
                defaultRouteReflector=_defaultRouteReflector,
                routeReflectorBGPPeers=_routeReflectorBGPPeers,
            )
        return None  # pragma: no cover


class RouteReflectorStateStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'RouteReflectorStateStatus | None':
        if obj:
            return RouteReflectorStateStatus(
            )
        return None  # pragma: no cover


class RouteReflectorState:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: RouteReflectorStateSpec | None = None,
        status: RouteReflectorStateStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = ROUTEREFLECTORSTATE_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'RouteReflectorState | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = RouteReflectorStateSpec.from_input(obj.get(Y_SPEC, None))
            _status = RouteReflectorStateStatus.from_input(obj.get(Y_STATUS))
            return RouteReflectorState(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class RouteReflectorStateList:
    def __init__(
        self,
        items: list[RouteReflectorState],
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
    def from_input(obj) -> 'RouteReflectorStateList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return RouteReflectorStateList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover
