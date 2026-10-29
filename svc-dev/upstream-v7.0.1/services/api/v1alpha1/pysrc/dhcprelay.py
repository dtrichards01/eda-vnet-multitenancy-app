#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
Y_SERVERS = 'servers'
Y_ROUTER = 'router'
Y_ROUTEDINTERFACESELECTOR = 'routedInterfaceSelector'
Y_IRBINTERFACESELECTOR = 'irbInterfaceSelector'
Y_GIADDRESS = 'giAddress'
Y_SUBOPTIONS = 'subOptions'
# Package objects (GVK Schemas)
DHCPRELAY_SCHEMA = eda.Schema(group='services.eda.nokia.com', version='v1alpha1', kind='DHCPRelay')


class DHCPRelaySpec:
    def __init__(
        self,
        servers: list[str],
        router: str | None = None,
        routedInterfaceSelector: list[str] | None = None,
        irbInterfaceSelector: list[str] | None = None,
        giAddress: bool | None = None,
        subOptions: list[str] | None = None,
    ):
        self.servers = servers
        self.router = router
        self.routedInterfaceSelector = routedInterfaceSelector
        self.irbInterfaceSelector = irbInterfaceSelector
        self.giAddress = giAddress
        self.subOptions = subOptions

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.servers is not None:
            _rval[Y_SERVERS] = self.servers
        if self.router is not None:
            _rval[Y_ROUTER] = self.router
        if self.routedInterfaceSelector is not None:
            _rval[Y_ROUTEDINTERFACESELECTOR] = self.routedInterfaceSelector
        if self.irbInterfaceSelector is not None:
            _rval[Y_IRBINTERFACESELECTOR] = self.irbInterfaceSelector
        if self.giAddress is not None:
            _rval[Y_GIADDRESS] = self.giAddress
        if self.subOptions is not None:
            _rval[Y_SUBOPTIONS] = self.subOptions
        return _rval

    @staticmethod
    def from_input(obj) -> 'DHCPRelaySpec | None':
        if obj:
            _servers = obj.get(Y_SERVERS)
            _router = obj.get(Y_ROUTER)
            _routedInterfaceSelector = obj.get(Y_ROUTEDINTERFACESELECTOR)
            _irbInterfaceSelector = obj.get(Y_IRBINTERFACESELECTOR)
            _giAddress = obj.get(Y_GIADDRESS)
            _subOptions = obj.get(Y_SUBOPTIONS)
            return DHCPRelaySpec(
                servers=_servers,
                router=_router,
                routedInterfaceSelector=_routedInterfaceSelector,
                irbInterfaceSelector=_irbInterfaceSelector,
                giAddress=_giAddress,
                subOptions=_subOptions,
            )
        return None  # pragma: no cover


class DHCPRelayStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'DHCPRelayStatus | None':
        if obj:
            return DHCPRelayStatus(
            )
        return None  # pragma: no cover


class DHCPRelay:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: DHCPRelaySpec | None = None,
        status: DHCPRelayStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = DHCPRELAY_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'DHCPRelay | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = DHCPRelaySpec.from_input(obj.get(Y_SPEC, None))
            _status = DHCPRelayStatus.from_input(obj.get(Y_STATUS))
            return DHCPRelay(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class DHCPRelayList:
    def __init__(
        self,
        items: list[DHCPRelay],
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
    def from_input(obj) -> 'DHCPRelayList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return DHCPRelayList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover
