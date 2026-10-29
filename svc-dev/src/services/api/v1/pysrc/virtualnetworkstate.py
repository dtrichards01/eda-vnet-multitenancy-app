#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
from .router import OSPFInstanceInfo
Y_ROUTERS = 'routers'
Y_BRIDGEDOMAINS = 'bridgeDomains'
Y_ROUTEDINTERFACES = 'routedInterfaces'
Y_IRBINTERFACES = 'irbInterfaces'
Y_VLANS = 'vlans'
Y_BRIDGEINTERFACES = 'bridgeInterfaces'
Y_BGPPEERS = 'bgpPeers'
Y_OSPFINSTANCES = 'ospfInstances'
# Package objects (GVK Schemas)
VIRTUALNETWORKSTATE_SCHEMA = eda.Schema(group='services.eda.nokia.com', version='v1', kind='VirtualNetworkState')


class VirtualNetworkStateSpec:
    def __init__(
        self,
        routers: list[str] | None = None,
        bridgeDomains: list[str] | None = None,
        routedInterfaces: list[str] | None = None,
        irbInterfaces: list[str] | None = None,
        vlans: list[str] | None = None,
        bridgeInterfaces: list[str] | None = None,
        bgpPeers: list[str] | None = None,
        ospfInstances: list[OSPFInstanceInfo] | None = None,
    ):
        self.routers = routers
        self.bridgeDomains = bridgeDomains
        self.routedInterfaces = routedInterfaces
        self.irbInterfaces = irbInterfaces
        self.vlans = vlans
        self.bridgeInterfaces = bridgeInterfaces
        self.bgpPeers = bgpPeers
        self.ospfInstances = ospfInstances

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.routers is not None:
            _rval[Y_ROUTERS] = self.routers
        if self.bridgeDomains is not None:
            _rval[Y_BRIDGEDOMAINS] = self.bridgeDomains
        if self.routedInterfaces is not None:
            _rval[Y_ROUTEDINTERFACES] = self.routedInterfaces
        if self.irbInterfaces is not None:
            _rval[Y_IRBINTERFACES] = self.irbInterfaces
        if self.vlans is not None:
            _rval[Y_VLANS] = self.vlans
        if self.bridgeInterfaces is not None:
            _rval[Y_BRIDGEINTERFACES] = self.bridgeInterfaces
        if self.bgpPeers is not None:
            _rval[Y_BGPPEERS] = self.bgpPeers
        if self.ospfInstances is not None:
            _rval[Y_OSPFINSTANCES] = [x.to_input() for x in self.ospfInstances]
        return _rval

    @staticmethod
    def from_input(obj) -> 'VirtualNetworkStateSpec | None':
        if obj:
            _routers = obj.get(Y_ROUTERS)
            _bridgeDomains = obj.get(Y_BRIDGEDOMAINS)
            _routedInterfaces = obj.get(Y_ROUTEDINTERFACES)
            _irbInterfaces = obj.get(Y_IRBINTERFACES)
            _vlans = obj.get(Y_VLANS)
            _bridgeInterfaces = obj.get(Y_BRIDGEINTERFACES)
            _bgpPeers = obj.get(Y_BGPPEERS)
            _ospfInstances = []
            if obj.get(Y_OSPFINSTANCES) is not None:
                for x in obj.get(Y_OSPFINSTANCES):
                    _ospfInstances.append(OSPFInstanceInfo.from_input(x))
            return VirtualNetworkStateSpec(
                routers=_routers,
                bridgeDomains=_bridgeDomains,
                routedInterfaces=_routedInterfaces,
                irbInterfaces=_irbInterfaces,
                vlans=_vlans,
                bridgeInterfaces=_bridgeInterfaces,
                bgpPeers=_bgpPeers,
                ospfInstances=_ospfInstances,
            )
        return None  # pragma: no cover


class VirtualNetworkStateStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'VirtualNetworkStateStatus | None':
        if obj:
            return VirtualNetworkStateStatus(
            )
        return None  # pragma: no cover


class VirtualNetworkState:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: VirtualNetworkStateSpec | None = None,
        status: VirtualNetworkStateStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = VIRTUALNETWORKSTATE_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'VirtualNetworkState | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = VirtualNetworkStateSpec.from_input(obj.get(Y_SPEC, None))
            _status = VirtualNetworkStateStatus.from_input(obj.get(Y_STATUS))
            return VirtualNetworkState(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class VirtualNetworkStateList:
    def __init__(
        self,
        items: list[VirtualNetworkState],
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
    def from_input(obj) -> 'VirtualNetworkStateList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return VirtualNetworkStateList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover
