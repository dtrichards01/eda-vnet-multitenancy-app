#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
from .routedinterface import InterfaceIPPrefix
from .vlanstate import SubInterface
Y_ROUTER = 'router'
Y_ROUTERCONFIGUREDNAME = 'routerConfiguredName'
Y_INTERFACES = 'interfaces'
Y_IPV4ADDRESSES = 'ipv4Addresses'
Y_IPV6ADDRESSES = 'ipv6Addresses'
# Package objects (GVK Schemas)
ROUTEDINTERFACESTATE_SCHEMA = eda.Schema(group='services.eda.nokia.com', version='v1', kind='RoutedInterfaceState')


class RoutedInterfaceStateSpec:
    def __init__(
        self,
        router: str,
        routerConfiguredName: str,
        interfaces: list[SubInterface],
        ipv4Addresses: list[InterfaceIPPrefix] | None = None,
        ipv6Addresses: list[InterfaceIPPrefix] | None = None,
    ):
        self.router = router
        self.routerConfiguredName = routerConfiguredName
        self.interfaces = interfaces
        self.ipv4Addresses = ipv4Addresses
        self.ipv6Addresses = ipv6Addresses

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.router is not None:
            _rval[Y_ROUTER] = self.router
        if self.routerConfiguredName is not None:
            _rval[Y_ROUTERCONFIGUREDNAME] = self.routerConfiguredName
        if self.interfaces is not None:
            _rval[Y_INTERFACES] = [x.to_input() for x in self.interfaces]
        if self.ipv4Addresses is not None:
            _rval[Y_IPV4ADDRESSES] = [x.to_input() for x in self.ipv4Addresses]
        if self.ipv6Addresses is not None:
            _rval[Y_IPV6ADDRESSES] = [x.to_input() for x in self.ipv6Addresses]
        return _rval

    @staticmethod
    def from_input(obj) -> 'RoutedInterfaceStateSpec | None':
        if obj:
            _router = obj.get(Y_ROUTER)
            _routerConfiguredName = obj.get(Y_ROUTERCONFIGUREDNAME)
            _interfaces = []
            if obj.get(Y_INTERFACES) is not None:
                for x in obj.get(Y_INTERFACES):
                    _interfaces.append(SubInterface.from_input(x))
            _ipv4Addresses = []
            if obj.get(Y_IPV4ADDRESSES) is not None:
                for x in obj.get(Y_IPV4ADDRESSES):
                    _ipv4Addresses.append(InterfaceIPPrefix.from_input(x))
            _ipv6Addresses = []
            if obj.get(Y_IPV6ADDRESSES) is not None:
                for x in obj.get(Y_IPV6ADDRESSES):
                    _ipv6Addresses.append(InterfaceIPPrefix.from_input(x))
            return RoutedInterfaceStateSpec(
                router=_router,
                routerConfiguredName=_routerConfiguredName,
                interfaces=_interfaces,
                ipv4Addresses=_ipv4Addresses,
                ipv6Addresses=_ipv6Addresses,
            )
        return None  # pragma: no cover


class RoutedInterfaceStateStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'RoutedInterfaceStateStatus | None':
        if obj:
            return RoutedInterfaceStateStatus(
            )
        return None  # pragma: no cover


class RoutedInterfaceState:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: RoutedInterfaceStateSpec | None = None,
        status: RoutedInterfaceStateStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = ROUTEDINTERFACESTATE_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'RoutedInterfaceState | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = RoutedInterfaceStateSpec.from_input(obj.get(Y_SPEC, None))
            _status = RoutedInterfaceStateStatus.from_input(obj.get(Y_STATUS))
            return RoutedInterfaceState(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class RoutedInterfaceStateList:
    def __init__(
        self,
        items: list[RoutedInterfaceState],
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
    def from_input(obj) -> 'RoutedInterfaceStateList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return RoutedInterfaceStateList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover
