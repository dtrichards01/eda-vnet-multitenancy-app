#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
from .bridgedomain import BridgeDomainSpec
from .bridgeinterface import BridgeInterfaceSpec
from .irbinterface import IRBInterfaceSpec
from .routedinterface import RoutedInterfaceSpec
from .router import RouterSpec
from .vlan import VLANSpec
Y_SPEC = 'spec'
Y_BGP = 'bgp'
Y_ROUTINGPOLICIES = 'routingPolicies'
Y_STATICROUTES = 'staticRoutes'
Y_OSPF = 'ospf'
Y_POLICIES = 'policies'
Y_PREFIXSETS = 'prefixSets'
Y_BGPGROUPS = 'bgpGroups'
Y_BGPPEERS = 'bgpPeers'
Y_OSPFAREAS = 'ospfAreas'
Y_OSPFINTERFACES = 'ospfInterfaces'
Y_ROUTERS = 'routers'
Y_BRIDGEDOMAINS = 'bridgeDomains'
Y_VLANS = 'vlans'
Y_ROUTEDINTERFACES = 'routedInterfaces'
Y_IRBINTERFACES = 'irbInterfaces'
Y_PROTOCOLS = 'protocols'
Y_BRIDGEINTERFACES = 'bridgeInterfaces'
Y_HEALTH = 'health'
Y_HEALTHSCOREREASON = 'healthScoreReason'
Y_OPERATIONALSTATE = 'operationalState'
Y_LASTCHANGE = 'lastChange'
Y_NODES = 'nodes'
Y_NUMNODES = 'numNodes'
Y_NUMSUBINTERFACES = 'numSubInterfaces'
Y_NUMSUBINTERFACESOPERDOWN = 'numSubInterfacesOperDown'
Y_NUMIRBINTERFACES = 'numIRBInterfaces'
Y_NUMIRBINTERFACESOPERDOWN = 'numIRBInterfacesOperDown'
Y_NUMROUTEDINTERFACES = 'numRoutedInterfaces'
Y_NUMROUTEDINTERFACESOPERDOWN = 'numRoutedInterfacesOperDown'
Y_NUMBGPPEERS = 'numBGPPeers'
Y_NUMBGPPEERSOPERDOWN = 'numBGPPeersOperDown'
Y_NUMOSPFINTERFACES = 'numOSPFInterfaces'
Y_NUMOSPFINTERFACESOPERDOWN = 'numOSPFInterfacesOperDown'
# Package objects (GVK Schemas)
VIRTUALNETWORK_SCHEMA = eda.Schema(group='services.eda.nokia.com', version='v1', kind='VirtualNetwork')


class VirtualNetworkBGPGroup:
    def __init__(
        self,
        name: str,
        spec: object,
    ):
        self.name = name
        self.spec = spec

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.name is not None:
            _rval[Y_NAME] = self.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec
        return _rval

    @staticmethod
    def from_input(obj) -> 'VirtualNetworkBGPGroup | None':
        if obj:
            _name = obj.get(Y_NAME)
            _spec = obj.get(Y_SPEC)
            return VirtualNetworkBGPGroup(
                name=_name,
                spec=_spec,
            )
        return None  # pragma: no cover


class VirtualNetworkBGPPeer:
    def __init__(
        self,
        name: str,
        spec: object,
    ):
        self.name = name
        self.spec = spec

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.name is not None:
            _rval[Y_NAME] = self.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec
        return _rval

    @staticmethod
    def from_input(obj) -> 'VirtualNetworkBGPPeer | None':
        if obj:
            _name = obj.get(Y_NAME)
            _spec = obj.get(Y_SPEC)
            return VirtualNetworkBGPPeer(
                name=_name,
                spec=_spec,
            )
        return None  # pragma: no cover


class VirtualNetworkBGP:
    def __init__(
        self,
        bgpGroups: list[VirtualNetworkBGPGroup] | None = None,
        bgpPeers: list[VirtualNetworkBGPPeer] | None = None,
    ):
        self.bgpGroups = bgpGroups
        self.bgpPeers = bgpPeers

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.bgpGroups is not None:
            _rval[Y_BGPGROUPS] = [x.to_input() for x in self.bgpGroups]
        if self.bgpPeers is not None:
            _rval[Y_BGPPEERS] = [x.to_input() for x in self.bgpPeers]
        return _rval

    @staticmethod
    def from_input(obj) -> 'VirtualNetworkBGP | None':
        if obj:
            _bgpGroups = []
            if obj.get(Y_BGPGROUPS) is not None:
                for x in obj.get(Y_BGPGROUPS):
                    _bgpGroups.append(VirtualNetworkBGPGroup.from_input(x))
            _bgpPeers = []
            if obj.get(Y_BGPPEERS) is not None:
                for x in obj.get(Y_BGPPEERS):
                    _bgpPeers.append(VirtualNetworkBGPPeer.from_input(x))
            return VirtualNetworkBGP(
                bgpGroups=_bgpGroups,
                bgpPeers=_bgpPeers,
            )
        return None  # pragma: no cover


class VirtualNetworkBridgeDomain:
    def __init__(
        self,
        name: str,
        spec: BridgeDomainSpec,
    ):
        self.name = name
        self.spec = spec

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.name is not None:
            _rval[Y_NAME] = self.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'VirtualNetworkBridgeDomain | None':
        if obj:
            _name = obj.get(Y_NAME)
            _spec = BridgeDomainSpec.from_input(obj.get(Y_SPEC))
            return VirtualNetworkBridgeDomain(
                name=_name,
                spec=_spec,
            )
        return None  # pragma: no cover


class VirtualNetworkBridgeInterface:
    def __init__(
        self,
        name: str,
        spec: BridgeInterfaceSpec,
    ):
        self.name = name
        self.spec = spec

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.name is not None:
            _rval[Y_NAME] = self.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'VirtualNetworkBridgeInterface | None':
        if obj:
            _name = obj.get(Y_NAME)
            _spec = BridgeInterfaceSpec.from_input(obj.get(Y_SPEC))
            return VirtualNetworkBridgeInterface(
                name=_name,
                spec=_spec,
            )
        return None  # pragma: no cover


class VirtualNetworkIRBInterface:
    def __init__(
        self,
        name: str,
        spec: IRBInterfaceSpec,
    ):
        self.name = name
        self.spec = spec

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.name is not None:
            _rval[Y_NAME] = self.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'VirtualNetworkIRBInterface | None':
        if obj:
            _name = obj.get(Y_NAME)
            _spec = IRBInterfaceSpec.from_input(obj.get(Y_SPEC))
            return VirtualNetworkIRBInterface(
                name=_name,
                spec=_spec,
            )
        return None  # pragma: no cover


class VirtualNetworkOSPFArea:
    def __init__(
        self,
        name: str,
        spec: object,
    ):
        self.name = name
        self.spec = spec

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.name is not None:
            _rval[Y_NAME] = self.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec
        return _rval

    @staticmethod
    def from_input(obj) -> 'VirtualNetworkOSPFArea | None':
        if obj:
            _name = obj.get(Y_NAME)
            _spec = obj.get(Y_SPEC)
            return VirtualNetworkOSPFArea(
                name=_name,
                spec=_spec,
            )
        return None  # pragma: no cover


class VirtualNetworkOSPFInterface:
    def __init__(
        self,
        name: str,
        spec: object,
    ):
        self.name = name
        self.spec = spec

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.name is not None:
            _rval[Y_NAME] = self.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec
        return _rval

    @staticmethod
    def from_input(obj) -> 'VirtualNetworkOSPFInterface | None':
        if obj:
            _name = obj.get(Y_NAME)
            _spec = obj.get(Y_SPEC)
            return VirtualNetworkOSPFInterface(
                name=_name,
                spec=_spec,
            )
        return None  # pragma: no cover


class VirtualNetworkOSPF:
    def __init__(
        self,
        name: str,
        spec: object,
        ospfAreas: list[VirtualNetworkOSPFArea] | None = None,
        ospfInterfaces: list[VirtualNetworkOSPFInterface] | None = None,
    ):
        self.name = name
        self.spec = spec
        self.ospfAreas = ospfAreas
        self.ospfInterfaces = ospfInterfaces

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.name is not None:
            _rval[Y_NAME] = self.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec
        if self.ospfAreas is not None:
            _rval[Y_OSPFAREAS] = [x.to_input() for x in self.ospfAreas]
        if self.ospfInterfaces is not None:
            _rval[Y_OSPFINTERFACES] = [x.to_input() for x in self.ospfInterfaces]
        return _rval

    @staticmethod
    def from_input(obj) -> 'VirtualNetworkOSPF | None':
        if obj:
            _name = obj.get(Y_NAME)
            _spec = obj.get(Y_SPEC)
            _ospfAreas = []
            if obj.get(Y_OSPFAREAS) is not None:
                for x in obj.get(Y_OSPFAREAS):
                    _ospfAreas.append(VirtualNetworkOSPFArea.from_input(x))
            _ospfInterfaces = []
            if obj.get(Y_OSPFINTERFACES) is not None:
                for x in obj.get(Y_OSPFINTERFACES):
                    _ospfInterfaces.append(VirtualNetworkOSPFInterface.from_input(x))
            return VirtualNetworkOSPF(
                name=_name,
                spec=_spec,
                ospfAreas=_ospfAreas,
                ospfInterfaces=_ospfInterfaces,
            )
        return None  # pragma: no cover


class VirtualNetworkOSPFInstance:
    def __init__(
        self,
        name: str,
        spec: object,
    ):
        self.name = name
        self.spec = spec

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.name is not None:
            _rval[Y_NAME] = self.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec
        return _rval

    @staticmethod
    def from_input(obj) -> 'VirtualNetworkOSPFInstance | None':
        if obj:
            _name = obj.get(Y_NAME)
            _spec = obj.get(Y_SPEC)
            return VirtualNetworkOSPFInstance(
                name=_name,
                spec=_spec,
            )
        return None  # pragma: no cover


class VirtualNetworkPolicies:
    def __init__(
        self,
        name: str,
        spec: object | None = None,
    ):
        self.name = name
        self.spec = spec

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.name is not None:
            _rval[Y_NAME] = self.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec
        return _rval

    @staticmethod
    def from_input(obj) -> 'VirtualNetworkPolicies | None':
        if obj:
            _name = obj.get(Y_NAME)
            _spec = obj.get(Y_SPEC)
            return VirtualNetworkPolicies(
                name=_name,
                spec=_spec,
            )
        return None  # pragma: no cover


class VirtualNetworkPrefixSet:
    def __init__(
        self,
        name: str,
        spec: object | None = None,
    ):
        self.name = name
        self.spec = spec

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.name is not None:
            _rval[Y_NAME] = self.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec
        return _rval

    @staticmethod
    def from_input(obj) -> 'VirtualNetworkPrefixSet | None':
        if obj:
            _name = obj.get(Y_NAME)
            _spec = obj.get(Y_SPEC)
            return VirtualNetworkPrefixSet(
                name=_name,
                spec=_spec,
            )
        return None  # pragma: no cover


class VirtualNetworkRoutingPolicies:
    def __init__(
        self,
        policies: list[VirtualNetworkPolicies] | None = None,
        prefixSets: list[VirtualNetworkPrefixSet] | None = None,
    ):
        self.policies = policies
        self.prefixSets = prefixSets

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.policies is not None:
            _rval[Y_POLICIES] = [x.to_input() for x in self.policies]
        if self.prefixSets is not None:
            _rval[Y_PREFIXSETS] = [x.to_input() for x in self.prefixSets]
        return _rval

    @staticmethod
    def from_input(obj) -> 'VirtualNetworkRoutingPolicies | None':
        if obj:
            _policies = []
            if obj.get(Y_POLICIES) is not None:
                for x in obj.get(Y_POLICIES):
                    _policies.append(VirtualNetworkPolicies.from_input(x))
            _prefixSets = []
            if obj.get(Y_PREFIXSETS) is not None:
                for x in obj.get(Y_PREFIXSETS):
                    _prefixSets.append(VirtualNetworkPrefixSet.from_input(x))
            return VirtualNetworkRoutingPolicies(
                policies=_policies,
                prefixSets=_prefixSets,
            )
        return None  # pragma: no cover


class VirtualNetworkStaticRoute:
    def __init__(
        self,
        name: str,
        spec: object | None = None,
    ):
        self.name = name
        self.spec = spec

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.name is not None:
            _rval[Y_NAME] = self.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec
        return _rval

    @staticmethod
    def from_input(obj) -> 'VirtualNetworkStaticRoute | None':
        if obj:
            _name = obj.get(Y_NAME)
            _spec = obj.get(Y_SPEC)
            return VirtualNetworkStaticRoute(
                name=_name,
                spec=_spec,
            )
        return None  # pragma: no cover


class VirtualNetworkProtocols:
    def __init__(
        self,
        bgp: VirtualNetworkBGP | None = None,
        routingPolicies: VirtualNetworkRoutingPolicies | None = None,
        staticRoutes: list[VirtualNetworkStaticRoute] | None = None,
        ospf: list[VirtualNetworkOSPF] | None = None,
    ):
        self.bgp = bgp
        self.routingPolicies = routingPolicies
        self.staticRoutes = staticRoutes
        self.ospf = ospf

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.bgp is not None:
            _rval[Y_BGP] = self.bgp.to_input()
        if self.routingPolicies is not None:
            _rval[Y_ROUTINGPOLICIES] = self.routingPolicies.to_input()
        if self.staticRoutes is not None:
            _rval[Y_STATICROUTES] = [x.to_input() for x in self.staticRoutes]
        if self.ospf is not None:
            _rval[Y_OSPF] = [x.to_input() for x in self.ospf]
        return _rval

    @staticmethod
    def from_input(obj) -> 'VirtualNetworkProtocols | None':
        if obj:
            _bgp = VirtualNetworkBGP.from_input(obj.get(Y_BGP))
            _routingPolicies = VirtualNetworkRoutingPolicies.from_input(obj.get(Y_ROUTINGPOLICIES))
            _staticRoutes = []
            if obj.get(Y_STATICROUTES) is not None:
                for x in obj.get(Y_STATICROUTES):
                    _staticRoutes.append(VirtualNetworkStaticRoute.from_input(x))
            _ospf = []
            if obj.get(Y_OSPF) is not None:
                for x in obj.get(Y_OSPF):
                    _ospf.append(VirtualNetworkOSPF.from_input(x))
            return VirtualNetworkProtocols(
                bgp=_bgp,
                routingPolicies=_routingPolicies,
                staticRoutes=_staticRoutes,
                ospf=_ospf,
            )
        return None  # pragma: no cover


class VirtualNetworkRoutedInterface:
    def __init__(
        self,
        name: str,
        spec: RoutedInterfaceSpec,
    ):
        self.name = name
        self.spec = spec

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.name is not None:
            _rval[Y_NAME] = self.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'VirtualNetworkRoutedInterface | None':
        if obj:
            _name = obj.get(Y_NAME)
            _spec = RoutedInterfaceSpec.from_input(obj.get(Y_SPEC))
            return VirtualNetworkRoutedInterface(
                name=_name,
                spec=_spec,
            )
        return None  # pragma: no cover


class VirtualNetworkRouter:
    def __init__(
        self,
        name: str,
        spec: RouterSpec,
    ):
        self.name = name
        self.spec = spec

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.name is not None:
            _rval[Y_NAME] = self.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'VirtualNetworkRouter | None':
        if obj:
            _name = obj.get(Y_NAME)
            _spec = RouterSpec.from_input(obj.get(Y_SPEC))
            return VirtualNetworkRouter(
                name=_name,
                spec=_spec,
            )
        return None  # pragma: no cover


class VirtualNetworkVLAN:
    def __init__(
        self,
        name: str,
        spec: VLANSpec,
    ):
        self.name = name
        self.spec = spec

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.name is not None:
            _rval[Y_NAME] = self.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'VirtualNetworkVLAN | None':
        if obj:
            _name = obj.get(Y_NAME)
            _spec = VLANSpec.from_input(obj.get(Y_SPEC))
            return VirtualNetworkVLAN(
                name=_name,
                spec=_spec,
            )
        return None  # pragma: no cover


class VirtualNetworkSpec:
    def __init__(
        self,
        routers: list[VirtualNetworkRouter] | None = None,
        bridgeDomains: list[VirtualNetworkBridgeDomain] | None = None,
        vlans: list[VirtualNetworkVLAN] | None = None,
        routedInterfaces: list[VirtualNetworkRoutedInterface] | None = None,
        irbInterfaces: list[VirtualNetworkIRBInterface] | None = None,
        protocols: VirtualNetworkProtocols | None = None,
        bridgeInterfaces: list[VirtualNetworkBridgeInterface] | None = None,
    ):
        self.routers = routers
        self.bridgeDomains = bridgeDomains
        self.vlans = vlans
        self.routedInterfaces = routedInterfaces
        self.irbInterfaces = irbInterfaces
        self.protocols = protocols
        self.bridgeInterfaces = bridgeInterfaces

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.routers is not None:
            _rval[Y_ROUTERS] = [x.to_input() for x in self.routers]
        if self.bridgeDomains is not None:
            _rval[Y_BRIDGEDOMAINS] = [x.to_input() for x in self.bridgeDomains]
        if self.vlans is not None:
            _rval[Y_VLANS] = [x.to_input() for x in self.vlans]
        if self.routedInterfaces is not None:
            _rval[Y_ROUTEDINTERFACES] = [x.to_input() for x in self.routedInterfaces]
        if self.irbInterfaces is not None:
            _rval[Y_IRBINTERFACES] = [x.to_input() for x in self.irbInterfaces]
        if self.protocols is not None:
            _rval[Y_PROTOCOLS] = self.protocols.to_input()
        if self.bridgeInterfaces is not None:
            _rval[Y_BRIDGEINTERFACES] = [x.to_input() for x in self.bridgeInterfaces]
        return _rval

    @staticmethod
    def from_input(obj) -> 'VirtualNetworkSpec | None':
        if obj:
            _routers = []
            if obj.get(Y_ROUTERS) is not None:
                for x in obj.get(Y_ROUTERS):
                    _routers.append(VirtualNetworkRouter.from_input(x))
            _bridgeDomains = []
            if obj.get(Y_BRIDGEDOMAINS) is not None:
                for x in obj.get(Y_BRIDGEDOMAINS):
                    _bridgeDomains.append(VirtualNetworkBridgeDomain.from_input(x))
            _vlans = []
            if obj.get(Y_VLANS) is not None:
                for x in obj.get(Y_VLANS):
                    _vlans.append(VirtualNetworkVLAN.from_input(x))
            _routedInterfaces = []
            if obj.get(Y_ROUTEDINTERFACES) is not None:
                for x in obj.get(Y_ROUTEDINTERFACES):
                    _routedInterfaces.append(VirtualNetworkRoutedInterface.from_input(x))
            _irbInterfaces = []
            if obj.get(Y_IRBINTERFACES) is not None:
                for x in obj.get(Y_IRBINTERFACES):
                    _irbInterfaces.append(VirtualNetworkIRBInterface.from_input(x))
            _protocols = VirtualNetworkProtocols.from_input(obj.get(Y_PROTOCOLS))
            _bridgeInterfaces = []
            if obj.get(Y_BRIDGEINTERFACES) is not None:
                for x in obj.get(Y_BRIDGEINTERFACES):
                    _bridgeInterfaces.append(VirtualNetworkBridgeInterface.from_input(x))
            return VirtualNetworkSpec(
                routers=_routers,
                bridgeDomains=_bridgeDomains,
                vlans=_vlans,
                routedInterfaces=_routedInterfaces,
                irbInterfaces=_irbInterfaces,
                protocols=_protocols,
                bridgeInterfaces=_bridgeInterfaces,
            )
        return None  # pragma: no cover


class VirtualNetworkStatus:
    def __init__(
        self,
        health: int | None = None,
        healthScoreReason: str | None = None,
        operationalState: str | None = None,
        lastChange: str | None = None,
        nodes: list[str] | None = None,
        numNodes: int | None = None,
        numSubInterfaces: int | None = None,
        numSubInterfacesOperDown: int | None = None,
        numIRBInterfaces: int | None = None,
        numIRBInterfacesOperDown: int | None = None,
        numRoutedInterfaces: int | None = None,
        numRoutedInterfacesOperDown: int | None = None,
        numBGPPeers: int | None = None,
        numBGPPeersOperDown: int | None = None,
        numOSPFInterfaces: int | None = None,
        numOSPFInterfacesOperDown: int | None = None,
    ):
        self.health = health
        self.healthScoreReason = healthScoreReason
        self.operationalState = operationalState
        self.lastChange = lastChange
        self.nodes = nodes
        self.numNodes = numNodes
        self.numSubInterfaces = numSubInterfaces
        self.numSubInterfacesOperDown = numSubInterfacesOperDown
        self.numIRBInterfaces = numIRBInterfaces
        self.numIRBInterfacesOperDown = numIRBInterfacesOperDown
        self.numRoutedInterfaces = numRoutedInterfaces
        self.numRoutedInterfacesOperDown = numRoutedInterfacesOperDown
        self.numBGPPeers = numBGPPeers
        self.numBGPPeersOperDown = numBGPPeersOperDown
        self.numOSPFInterfaces = numOSPFInterfaces
        self.numOSPFInterfacesOperDown = numOSPFInterfacesOperDown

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
        if self.nodes is not None:
            _rval[Y_NODES] = self.nodes
        if self.numNodes is not None:
            _rval[Y_NUMNODES] = self.numNodes
        if self.numSubInterfaces is not None:
            _rval[Y_NUMSUBINTERFACES] = self.numSubInterfaces
        if self.numSubInterfacesOperDown is not None:
            _rval[Y_NUMSUBINTERFACESOPERDOWN] = self.numSubInterfacesOperDown
        if self.numIRBInterfaces is not None:
            _rval[Y_NUMIRBINTERFACES] = self.numIRBInterfaces
        if self.numIRBInterfacesOperDown is not None:
            _rval[Y_NUMIRBINTERFACESOPERDOWN] = self.numIRBInterfacesOperDown
        if self.numRoutedInterfaces is not None:
            _rval[Y_NUMROUTEDINTERFACES] = self.numRoutedInterfaces
        if self.numRoutedInterfacesOperDown is not None:
            _rval[Y_NUMROUTEDINTERFACESOPERDOWN] = self.numRoutedInterfacesOperDown
        if self.numBGPPeers is not None:
            _rval[Y_NUMBGPPEERS] = self.numBGPPeers
        if self.numBGPPeersOperDown is not None:
            _rval[Y_NUMBGPPEERSOPERDOWN] = self.numBGPPeersOperDown
        if self.numOSPFInterfaces is not None:
            _rval[Y_NUMOSPFINTERFACES] = self.numOSPFInterfaces
        if self.numOSPFInterfacesOperDown is not None:
            _rval[Y_NUMOSPFINTERFACESOPERDOWN] = self.numOSPFInterfacesOperDown
        return _rval

    @staticmethod
    def from_input(obj) -> 'VirtualNetworkStatus | None':
        if obj:
            _health = obj.get(Y_HEALTH)
            _healthScoreReason = obj.get(Y_HEALTHSCOREREASON)
            _operationalState = obj.get(Y_OPERATIONALSTATE)
            _lastChange = obj.get(Y_LASTCHANGE)
            _nodes = obj.get(Y_NODES)
            _numNodes = obj.get(Y_NUMNODES)
            _numSubInterfaces = obj.get(Y_NUMSUBINTERFACES)
            _numSubInterfacesOperDown = obj.get(Y_NUMSUBINTERFACESOPERDOWN)
            _numIRBInterfaces = obj.get(Y_NUMIRBINTERFACES)
            _numIRBInterfacesOperDown = obj.get(Y_NUMIRBINTERFACESOPERDOWN)
            _numRoutedInterfaces = obj.get(Y_NUMROUTEDINTERFACES)
            _numRoutedInterfacesOperDown = obj.get(Y_NUMROUTEDINTERFACESOPERDOWN)
            _numBGPPeers = obj.get(Y_NUMBGPPEERS)
            _numBGPPeersOperDown = obj.get(Y_NUMBGPPEERSOPERDOWN)
            _numOSPFInterfaces = obj.get(Y_NUMOSPFINTERFACES)
            _numOSPFInterfacesOperDown = obj.get(Y_NUMOSPFINTERFACESOPERDOWN)
            return VirtualNetworkStatus(
                health=_health,
                healthScoreReason=_healthScoreReason,
                operationalState=_operationalState,
                lastChange=_lastChange,
                nodes=_nodes,
                numNodes=_numNodes,
                numSubInterfaces=_numSubInterfaces,
                numSubInterfacesOperDown=_numSubInterfacesOperDown,
                numIRBInterfaces=_numIRBInterfaces,
                numIRBInterfacesOperDown=_numIRBInterfacesOperDown,
                numRoutedInterfaces=_numRoutedInterfaces,
                numRoutedInterfacesOperDown=_numRoutedInterfacesOperDown,
                numBGPPeers=_numBGPPeers,
                numBGPPeersOperDown=_numBGPPeersOperDown,
                numOSPFInterfaces=_numOSPFInterfaces,
                numOSPFInterfacesOperDown=_numOSPFInterfacesOperDown,
            )
        return None  # pragma: no cover


class VirtualNetwork:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: VirtualNetworkSpec | None = None,
        status: VirtualNetworkStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = VIRTUALNETWORK_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'VirtualNetwork | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = VirtualNetworkSpec.from_input(obj.get(Y_SPEC, None))
            _status = VirtualNetworkStatus.from_input(obj.get(Y_STATUS))
            return VirtualNetwork(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class VirtualNetworkList:
    def __init__(
        self,
        items: list[VirtualNetwork],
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
    def from_input(obj) -> 'VirtualNetworkList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return VirtualNetworkList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover
