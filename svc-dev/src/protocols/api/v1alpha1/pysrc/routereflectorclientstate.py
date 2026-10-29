#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
Y_DEFAULTROUTEREFLECTORCLIENT = 'defaultRouteReflectorClient'
Y_ROUTEREFLECTORCLIENTBGPPEERS = 'routeReflectorClientBGPPeers'
# Package objects (GVK Schemas)
ROUTEREFLECTORCLIENTSTATE_SCHEMA = eda.Schema(group='protocols.eda.nokia.com', version='v1alpha1', kind='RouteReflectorClientState')


class RouteReflectorClientStateSpec:
    def __init__(
        self,
        defaultRouteReflectorClient: bool | None = None,
        routeReflectorClientBGPPeers: list[str] | None = None,
    ):
        self.defaultRouteReflectorClient = defaultRouteReflectorClient
        self.routeReflectorClientBGPPeers = routeReflectorClientBGPPeers

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.defaultRouteReflectorClient is not None:
            _rval[Y_DEFAULTROUTEREFLECTORCLIENT] = self.defaultRouteReflectorClient
        if self.routeReflectorClientBGPPeers is not None:
            _rval[Y_ROUTEREFLECTORCLIENTBGPPEERS] = self.routeReflectorClientBGPPeers
        return _rval

    @staticmethod
    def from_input(obj) -> 'RouteReflectorClientStateSpec | None':
        if obj:
            _defaultRouteReflectorClient = obj.get(Y_DEFAULTROUTEREFLECTORCLIENT)
            _routeReflectorClientBGPPeers = obj.get(Y_ROUTEREFLECTORCLIENTBGPPEERS)
            return RouteReflectorClientStateSpec(
                defaultRouteReflectorClient=_defaultRouteReflectorClient,
                routeReflectorClientBGPPeers=_routeReflectorClientBGPPeers,
            )
        return None  # pragma: no cover


class RouteReflectorClientStateStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'RouteReflectorClientStateStatus | None':
        if obj:
            return RouteReflectorClientStateStatus(
            )
        return None  # pragma: no cover


class RouteReflectorClientState:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: RouteReflectorClientStateSpec | None = None,
        status: RouteReflectorClientStateStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = ROUTEREFLECTORCLIENTSTATE_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'RouteReflectorClientState | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = RouteReflectorClientStateSpec.from_input(obj.get(Y_SPEC, None))
            _status = RouteReflectorClientStateStatus.from_input(obj.get(Y_STATUS))
            return RouteReflectorClientState(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class RouteReflectorClientStateList:
    def __init__(
        self,
        items: list[RouteReflectorClientState],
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
    def from_input(obj) -> 'RouteReflectorClientStateList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return RouteReflectorClientStateList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover
