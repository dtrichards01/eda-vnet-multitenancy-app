#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
Y_PEERIP = 'peerIP'
Y_NODE = 'node'
Y_NETWORKINSTANCENAME = 'networkInstanceName'
Y_DEFAULTNETWORKINSTANCE = 'defaultNetworkInstance'
Y_ROUTER = 'router'
Y_GROUP = 'group'
Y_OPERATINGSYSTEM = 'operatingSystem'
Y_AFISAFI = 'afiSAFI'
Y_DYNAMICNEIGHBOR = 'dynamicNeighbor'
Y_NODEINTERFACE = 'nodeInterface'
Y_SUBINTERFACEINDEX = 'subInterfaceIndex'
Y_INTERFACEKIND = 'interfaceKind'
Y_INTERFACE = 'interface'
# Package objects (GVK Schemas)
BGPPEERSTATE_SCHEMA = eda.Schema(group='protocols.eda.nokia.com', version='v1', kind='BGPPeerState')


class BGPPeerStateSpec:
    def __init__(
        self,
        networkInstanceName: str,
        defaultNetworkInstance: bool,
        router: str,
        dynamicNeighbor: bool,
        peerIP: str | None = None,
        node: str | None = None,
        group: str | None = None,
        operatingSystem: str | None = None,
        afiSAFI: list[str] | None = None,
        nodeInterface: str | None = None,
        subInterfaceIndex: int | None = None,
        interfaceKind: str | None = None,
        interface: str | None = None,
    ):
        self.networkInstanceName = networkInstanceName
        self.defaultNetworkInstance = defaultNetworkInstance
        self.router = router
        self.dynamicNeighbor = dynamicNeighbor
        self.peerIP = peerIP
        self.node = node
        self.group = group
        self.operatingSystem = operatingSystem
        self.afiSAFI = afiSAFI
        self.nodeInterface = nodeInterface
        self.subInterfaceIndex = subInterfaceIndex
        self.interfaceKind = interfaceKind
        self.interface = interface

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.networkInstanceName is not None:
            _rval[Y_NETWORKINSTANCENAME] = self.networkInstanceName
        if self.defaultNetworkInstance is not None:
            _rval[Y_DEFAULTNETWORKINSTANCE] = self.defaultNetworkInstance
        if self.router is not None:
            _rval[Y_ROUTER] = self.router
        if self.dynamicNeighbor is not None:
            _rval[Y_DYNAMICNEIGHBOR] = self.dynamicNeighbor
        if self.peerIP is not None:
            _rval[Y_PEERIP] = self.peerIP
        if self.node is not None:
            _rval[Y_NODE] = self.node
        if self.group is not None:
            _rval[Y_GROUP] = self.group
        if self.operatingSystem is not None:
            _rval[Y_OPERATINGSYSTEM] = self.operatingSystem
        if self.afiSAFI is not None:
            _rval[Y_AFISAFI] = self.afiSAFI
        if self.nodeInterface is not None:
            _rval[Y_NODEINTERFACE] = self.nodeInterface
        if self.subInterfaceIndex is not None:
            _rval[Y_SUBINTERFACEINDEX] = self.subInterfaceIndex
        if self.interfaceKind is not None:
            _rval[Y_INTERFACEKIND] = self.interfaceKind
        if self.interface is not None:
            _rval[Y_INTERFACE] = self.interface
        return _rval

    @staticmethod
    def from_input(obj) -> 'BGPPeerStateSpec | None':
        if obj:
            _networkInstanceName = obj.get(Y_NETWORKINSTANCENAME)
            _defaultNetworkInstance = obj.get(Y_DEFAULTNETWORKINSTANCE)
            _router = obj.get(Y_ROUTER)
            _dynamicNeighbor = obj.get(Y_DYNAMICNEIGHBOR, False)
            _peerIP = obj.get(Y_PEERIP)
            _node = obj.get(Y_NODE)
            _group = obj.get(Y_GROUP)
            _operatingSystem = obj.get(Y_OPERATINGSYSTEM)
            _afiSAFI = obj.get(Y_AFISAFI)
            _nodeInterface = obj.get(Y_NODEINTERFACE)
            _subInterfaceIndex = obj.get(Y_SUBINTERFACEINDEX)
            _interfaceKind = obj.get(Y_INTERFACEKIND)
            _interface = obj.get(Y_INTERFACE)
            return BGPPeerStateSpec(
                networkInstanceName=_networkInstanceName,
                defaultNetworkInstance=_defaultNetworkInstance,
                router=_router,
                dynamicNeighbor=_dynamicNeighbor,
                peerIP=_peerIP,
                node=_node,
                group=_group,
                operatingSystem=_operatingSystem,
                afiSAFI=_afiSAFI,
                nodeInterface=_nodeInterface,
                subInterfaceIndex=_subInterfaceIndex,
                interfaceKind=_interfaceKind,
                interface=_interface,
            )
        return None  # pragma: no cover


class BGPPeerStateStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'BGPPeerStateStatus | None':
        if obj:
            return BGPPeerStateStatus(
            )
        return None  # pragma: no cover


class BGPPeerState:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: BGPPeerStateSpec | None = None,
        status: BGPPeerStateStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = BGPPEERSTATE_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'BGPPeerState | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = BGPPeerStateSpec.from_input(obj.get(Y_SPEC, None))
            _status = BGPPeerStateStatus.from_input(obj.get(Y_STATUS))
            return BGPPeerState(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class BGPPeerStateList:
    def __init__(
        self,
        items: list[BGPPeerState],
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
    def from_input(obj) -> 'BGPPeerStateList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return BGPPeerStateList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover
