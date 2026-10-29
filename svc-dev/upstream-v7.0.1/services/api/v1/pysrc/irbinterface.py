#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
from .bridgedomain import BFD
from .routedinterface import L3ProxyARPND
from .servicescommon import Egress, IPv4Parameters, IPv6RouterAdvertisement, Ingress

ENUM_IRBINTERFACESPECLEARNUNSOLICITED_BOTH = 'BOTH'
ENUM_IRBINTERFACESPECLEARNUNSOLICITED_GLOBAL = 'GLOBAL'
ENUM_IRBINTERFACESPECLEARNUNSOLICITED_LINK_LOCAL = 'LINK-LOCAL'
ENUM_IRBINTERFACESPECLEARNUNSOLICITED_NONE = 'NONE'

ENUM_IRBINTERFACESPECUNNUMBERED_IPV6 = 'IPV6'
Y_DESCRIPTION = 'description'
Y_BRIDGEDOMAIN = 'bridgeDomain'
Y_ROUTER = 'router'
Y_IPMTU = 'ipMTU'
Y_LEARNUNSOLICITED = 'learnUnsolicited'
Y_IPADDRESSES = 'ipAddresses'
Y_UNNUMBERED = 'unnumbered'
Y_IPV6ROUTERADVERTISEMENT = 'ipv6RouterAdvertisement'
Y_ANYCASTGATEWAYMAC = 'anycastGatewayMAC'
Y_VIRTUALIPDISCOVERY = 'virtualIPDiscovery'
Y_BFD = 'bfd'
Y_INGRESS = 'ingress'
Y_EGRESS = 'egress'
Y_EVPNROUTEADVERTISEMENTTYPE = 'evpnRouteAdvertisementType'
Y_HOSTROUTEPOPULATE = 'hostRoutePopulate'
Y_L3PROXYARPND = 'l3ProxyARPND'
Y_ARPTIMEOUT = 'arpTimeout'
Y_IPV4PARAMETERS = 'ipv4Parameters'
Y_IPV4ADDRESS = 'ipv4Address'
Y_IPV6ADDRESS = 'ipv6Address'
Y_NODE = 'node'
Y_IPPREFIX = 'ipPrefix'
Y_PRIMARY = 'primary'
Y_ADDRESS = 'address'
Y_VLANTOPROBE = 'vlanToProbe'
Y_BRIDGEINTERFACETOPROBE = 'bridgeInterfaceToProbe'
Y_PROBEINTERVAL = 'probeInterval'
Y_ALLOWEDMAC = 'allowedMAC'
Y_ARPSTATIC = 'arpStatic'
Y_ARPDYNAMIC = 'arpDynamic'
Y_NDSTATIC = 'ndStatic'
Y_NDDYNAMIC = 'ndDynamic'
Y_RFC9135SYMMETRICMODE = 'rfc9135SymmetricMode'
Y_DYNAMIC = 'dynamic'
Y_EVPN = 'evpn'
Y_STATIC = 'static'
Y_HEALTH = 'health'
Y_HEALTHSCOREREASON = 'healthScoreReason'
Y_OPERATIONALSTATE = 'operationalState'
Y_LASTCHANGE = 'lastChange'
Y_INTERFACES = 'interfaces'
Y_NODEINTERFACE = 'nodeInterface'
Y_IPV4ADDRESSES = 'ipv4Addresses'
Y_IPV6ADDRESSES = 'ipv6Addresses'
Y_OPERATINGSYSTEM = 'operatingSystem'
Y_ENABLED = 'enabled'
# Package objects (GVK Schemas)
IRBINTERFACE_SCHEMA = eda.Schema(group='services.eda.nokia.com', version='v1', kind='IRBInterface')


class EVPNRouteAdvertisementType:
    def __init__(
        self,
        arpStatic: bool | None = None,
        arpDynamic: bool | None = None,
        ndStatic: bool | None = None,
        ndDynamic: bool | None = None,
        rfc9135SymmetricMode: bool | None = None,
    ):
        self.arpStatic = arpStatic
        self.arpDynamic = arpDynamic
        self.ndStatic = ndStatic
        self.ndDynamic = ndDynamic
        self.rfc9135SymmetricMode = rfc9135SymmetricMode

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.arpStatic is not None:
            _rval[Y_ARPSTATIC] = self.arpStatic
        if self.arpDynamic is not None:
            _rval[Y_ARPDYNAMIC] = self.arpDynamic
        if self.ndStatic is not None:
            _rval[Y_NDSTATIC] = self.ndStatic
        if self.ndDynamic is not None:
            _rval[Y_NDDYNAMIC] = self.ndDynamic
        if self.rfc9135SymmetricMode is not None:
            _rval[Y_RFC9135SYMMETRICMODE] = self.rfc9135SymmetricMode
        return _rval

    @staticmethod
    def from_input(obj) -> 'EVPNRouteAdvertisementType | None':
        if obj:
            _arpStatic = obj.get(Y_ARPSTATIC, False)
            _arpDynamic = obj.get(Y_ARPDYNAMIC, False)
            _ndStatic = obj.get(Y_NDSTATIC, False)
            _ndDynamic = obj.get(Y_NDDYNAMIC, False)
            _rfc9135SymmetricMode = obj.get(Y_RFC9135SYMMETRICMODE)
            return EVPNRouteAdvertisementType(
                arpStatic=_arpStatic,
                arpDynamic=_arpDynamic,
                ndStatic=_ndStatic,
                ndDynamic=_ndDynamic,
                rfc9135SymmetricMode=_rfc9135SymmetricMode,
            )
        return None  # pragma: no cover


class HostRoutePopulate:
    def __init__(
        self,
        dynamic: bool | None = None,
        evpn: bool | None = None,
        static: bool | None = None,
    ):
        self.dynamic = dynamic
        self.evpn = evpn
        self.static = static

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.dynamic is not None:
            _rval[Y_DYNAMIC] = self.dynamic
        if self.evpn is not None:
            _rval[Y_EVPN] = self.evpn
        if self.static is not None:
            _rval[Y_STATIC] = self.static
        return _rval

    @staticmethod
    def from_input(obj) -> 'HostRoutePopulate | None':
        if obj:
            _dynamic = obj.get(Y_DYNAMIC, True)
            _evpn = obj.get(Y_EVPN, False)
            _static = obj.get(Y_STATIC, True)
            return HostRoutePopulate(
                dynamic=_dynamic,
                evpn=_evpn,
                static=_static,
            )
        return None  # pragma: no cover


class IRBIPPrefix:
    def __init__(
        self,
        ipPrefix: str,
        primary: bool | None = None,
    ):
        self.ipPrefix = ipPrefix
        self.primary = primary

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.ipPrefix is not None:
            _rval[Y_IPPREFIX] = self.ipPrefix
        if self.primary is not None:
            _rval[Y_PRIMARY] = self.primary
        return _rval

    @staticmethod
    def from_input(obj) -> 'IRBIPPrefix | None':
        if obj:
            _ipPrefix = obj.get(Y_IPPREFIX)
            _primary = obj.get(Y_PRIMARY)
            return IRBIPPrefix(
                ipPrefix=_ipPrefix,
                primary=_primary,
            )
        return None  # pragma: no cover


class InterfaceIPAddress:
    def __init__(
        self,
        ipv4Address: IRBIPPrefix | None = None,
        ipv6Address: IRBIPPrefix | None = None,
        node: str | None = None,
    ):
        self.ipv4Address = ipv4Address
        self.ipv6Address = ipv6Address
        self.node = node

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.ipv4Address is not None:
            _rval[Y_IPV4ADDRESS] = self.ipv4Address.to_input()
        if self.ipv6Address is not None:
            _rval[Y_IPV6ADDRESS] = self.ipv6Address.to_input()
        if self.node is not None:
            _rval[Y_NODE] = self.node
        return _rval

    @staticmethod
    def from_input(obj) -> 'InterfaceIPAddress | None':
        if obj:
            _ipv4Address = IRBIPPrefix.from_input(obj.get(Y_IPV4ADDRESS))
            _ipv6Address = IRBIPPrefix.from_input(obj.get(Y_IPV6ADDRESS))
            _node = obj.get(Y_NODE)
            return InterfaceIPAddress(
                ipv4Address=_ipv4Address,
                ipv6Address=_ipv6Address,
                node=_node,
            )
        return None  # pragma: no cover


class VirtualIPDiscovery:
    def __init__(
        self,
        address: str,
        vlanToProbe: list[str] | None = None,
        bridgeInterfaceToProbe: list[str] | None = None,
        probeInterval: int | None = None,
        allowedMAC: list[str] | None = None,
    ):
        self.address = address
        self.vlanToProbe = vlanToProbe
        self.bridgeInterfaceToProbe = bridgeInterfaceToProbe
        self.probeInterval = probeInterval
        self.allowedMAC = allowedMAC

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.address is not None:
            _rval[Y_ADDRESS] = self.address
        if self.vlanToProbe is not None:
            _rval[Y_VLANTOPROBE] = self.vlanToProbe
        if self.bridgeInterfaceToProbe is not None:
            _rval[Y_BRIDGEINTERFACETOPROBE] = self.bridgeInterfaceToProbe
        if self.probeInterval is not None:
            _rval[Y_PROBEINTERVAL] = self.probeInterval
        if self.allowedMAC is not None:
            _rval[Y_ALLOWEDMAC] = self.allowedMAC
        return _rval

    @staticmethod
    def from_input(obj) -> 'VirtualIPDiscovery | None':
        if obj:
            _address = obj.get(Y_ADDRESS)
            _vlanToProbe = obj.get(Y_VLANTOPROBE)
            _bridgeInterfaceToProbe = obj.get(Y_BRIDGEINTERFACETOPROBE)
            _probeInterval = obj.get(Y_PROBEINTERVAL, 0)
            _allowedMAC = obj.get(Y_ALLOWEDMAC)
            return VirtualIPDiscovery(
                address=_address,
                vlanToProbe=_vlanToProbe,
                bridgeInterfaceToProbe=_bridgeInterfaceToProbe,
                probeInterval=_probeInterval,
                allowedMAC=_allowedMAC,
            )
        return None  # pragma: no cover


class IRBInterfaceSpec:
    def __init__(
        self,
        bridgeDomain: str,
        router: str,
        description: str | None = None,
        ipMTU: int | None = None,
        learnUnsolicited: str | None = None,
        ipAddresses: list[InterfaceIPAddress] | None = None,
        unnumbered: str | None = None,
        ipv6RouterAdvertisement: IPv6RouterAdvertisement | None = None,
        anycastGatewayMAC: str | None = None,
        virtualIPDiscovery: list[VirtualIPDiscovery] | None = None,
        bfd: BFD | None = None,
        ingress: Ingress | None = None,
        egress: Egress | None = None,
        evpnRouteAdvertisementType: EVPNRouteAdvertisementType | None = None,
        hostRoutePopulate: HostRoutePopulate | None = None,
        l3ProxyARPND: L3ProxyARPND | None = None,
        arpTimeout: int | None = None,
        ipv4Parameters: IPv4Parameters | None = None,
    ):
        self.bridgeDomain = bridgeDomain
        self.router = router
        self.description = description
        self.ipMTU = ipMTU
        self.learnUnsolicited = learnUnsolicited
        self.ipAddresses = ipAddresses
        self.unnumbered = unnumbered
        self.ipv6RouterAdvertisement = ipv6RouterAdvertisement
        self.anycastGatewayMAC = anycastGatewayMAC
        self.virtualIPDiscovery = virtualIPDiscovery
        self.bfd = bfd
        self.ingress = ingress
        self.egress = egress
        self.evpnRouteAdvertisementType = evpnRouteAdvertisementType
        self.hostRoutePopulate = hostRoutePopulate
        self.l3ProxyARPND = l3ProxyARPND
        self.arpTimeout = arpTimeout
        self.ipv4Parameters = ipv4Parameters

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.bridgeDomain is not None:
            _rval[Y_BRIDGEDOMAIN] = self.bridgeDomain
        if self.router is not None:
            _rval[Y_ROUTER] = self.router
        if self.description is not None:
            _rval[Y_DESCRIPTION] = self.description
        if self.ipMTU is not None:
            _rval[Y_IPMTU] = self.ipMTU
        if self.learnUnsolicited is not None:
            _rval[Y_LEARNUNSOLICITED] = self.learnUnsolicited
        if self.ipAddresses is not None:
            _rval[Y_IPADDRESSES] = [x.to_input() for x in self.ipAddresses]
        if self.unnumbered is not None:
            _rval[Y_UNNUMBERED] = self.unnumbered
        if self.ipv6RouterAdvertisement is not None:
            _rval[Y_IPV6ROUTERADVERTISEMENT] = self.ipv6RouterAdvertisement.to_input()
        if self.anycastGatewayMAC is not None:
            _rval[Y_ANYCASTGATEWAYMAC] = self.anycastGatewayMAC
        if self.virtualIPDiscovery is not None:
            _rval[Y_VIRTUALIPDISCOVERY] = [x.to_input() for x in self.virtualIPDiscovery]
        if self.bfd is not None:
            _rval[Y_BFD] = self.bfd.to_input()
        if self.ingress is not None:
            _rval[Y_INGRESS] = self.ingress.to_input()
        if self.egress is not None:
            _rval[Y_EGRESS] = self.egress.to_input()
        if self.evpnRouteAdvertisementType is not None:
            _rval[Y_EVPNROUTEADVERTISEMENTTYPE] = self.evpnRouteAdvertisementType.to_input()
        if self.hostRoutePopulate is not None:
            _rval[Y_HOSTROUTEPOPULATE] = self.hostRoutePopulate.to_input()
        if self.l3ProxyARPND is not None:
            _rval[Y_L3PROXYARPND] = self.l3ProxyARPND.to_input()
        if self.arpTimeout is not None:
            _rval[Y_ARPTIMEOUT] = self.arpTimeout
        if self.ipv4Parameters is not None:
            _rval[Y_IPV4PARAMETERS] = self.ipv4Parameters.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'IRBInterfaceSpec | None':
        if obj:
            _bridgeDomain = obj.get(Y_BRIDGEDOMAIN)
            _router = obj.get(Y_ROUTER)
            _description = obj.get(Y_DESCRIPTION)
            _ipMTU = obj.get(Y_IPMTU, 1500)
            _learnUnsolicited = obj.get(Y_LEARNUNSOLICITED, "NONE")
            _ipAddresses = []
            if obj.get(Y_IPADDRESSES) is not None:
                for x in obj.get(Y_IPADDRESSES):
                    _ipAddresses.append(InterfaceIPAddress.from_input(x))
            _unnumbered = obj.get(Y_UNNUMBERED)
            _ipv6RouterAdvertisement = IPv6RouterAdvertisement.from_input(obj.get(Y_IPV6ROUTERADVERTISEMENT))
            _anycastGatewayMAC = obj.get(Y_ANYCASTGATEWAYMAC)
            _virtualIPDiscovery = []
            if obj.get(Y_VIRTUALIPDISCOVERY) is not None:
                for x in obj.get(Y_VIRTUALIPDISCOVERY):
                    _virtualIPDiscovery.append(VirtualIPDiscovery.from_input(x))
            _bfd = BFD.from_input(obj.get(Y_BFD))
            _ingress = Ingress.from_input(obj.get(Y_INGRESS))
            _egress = Egress.from_input(obj.get(Y_EGRESS))
            _evpnRouteAdvertisementType = EVPNRouteAdvertisementType.from_input(obj.get(Y_EVPNROUTEADVERTISEMENTTYPE))
            _hostRoutePopulate = HostRoutePopulate.from_input(obj.get(Y_HOSTROUTEPOPULATE))
            _l3ProxyARPND = L3ProxyARPND.from_input(obj.get(Y_L3PROXYARPND))
            _arpTimeout = obj.get(Y_ARPTIMEOUT, 14400)
            _ipv4Parameters = IPv4Parameters.from_input(obj.get(Y_IPV4PARAMETERS))
            return IRBInterfaceSpec(
                bridgeDomain=_bridgeDomain,
                router=_router,
                description=_description,
                ipMTU=_ipMTU,
                learnUnsolicited=_learnUnsolicited,
                ipAddresses=_ipAddresses,
                unnumbered=_unnumbered,
                ipv6RouterAdvertisement=_ipv6RouterAdvertisement,
                anycastGatewayMAC=_anycastGatewayMAC,
                virtualIPDiscovery=_virtualIPDiscovery,
                bfd=_bfd,
                ingress=_ingress,
                egress=_egress,
                evpnRouteAdvertisementType=_evpnRouteAdvertisementType,
                hostRoutePopulate=_hostRoutePopulate,
                l3ProxyARPND=_l3ProxyARPND,
                arpTimeout=_arpTimeout,
                ipv4Parameters=_ipv4Parameters,
            )
        return None  # pragma: no cover


class InterfaceStatus:
    def __init__(
        self,
        nodeInterface: str,
        node: str,
        ipv4Addresses: list[IRBIPPrefix] | None = None,
        ipv6Addresses: list[IRBIPPrefix] | None = None,
        operatingSystem: str | None = None,
        enabled: bool | None = None,
        operationalState: str | None = None,
        lastChange: str | None = None,
    ):
        self.nodeInterface = nodeInterface
        self.node = node
        self.ipv4Addresses = ipv4Addresses
        self.ipv6Addresses = ipv6Addresses
        self.operatingSystem = operatingSystem
        self.enabled = enabled
        self.operationalState = operationalState
        self.lastChange = lastChange

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.nodeInterface is not None:
            _rval[Y_NODEINTERFACE] = self.nodeInterface
        if self.node is not None:
            _rval[Y_NODE] = self.node
        if self.ipv4Addresses is not None:
            _rval[Y_IPV4ADDRESSES] = [x.to_input() for x in self.ipv4Addresses]
        if self.ipv6Addresses is not None:
            _rval[Y_IPV6ADDRESSES] = [x.to_input() for x in self.ipv6Addresses]
        if self.operatingSystem is not None:
            _rval[Y_OPERATINGSYSTEM] = self.operatingSystem
        if self.enabled is not None:
            _rval[Y_ENABLED] = self.enabled
        if self.operationalState is not None:
            _rval[Y_OPERATIONALSTATE] = self.operationalState
        if self.lastChange is not None:
            _rval[Y_LASTCHANGE] = self.lastChange
        return _rval

    @staticmethod
    def from_input(obj) -> 'InterfaceStatus | None':
        if obj:
            _nodeInterface = obj.get(Y_NODEINTERFACE)
            _node = obj.get(Y_NODE)
            _ipv4Addresses = []
            if obj.get(Y_IPV4ADDRESSES) is not None:
                for x in obj.get(Y_IPV4ADDRESSES):
                    _ipv4Addresses.append(IRBIPPrefix.from_input(x))
            _ipv6Addresses = []
            if obj.get(Y_IPV6ADDRESSES) is not None:
                for x in obj.get(Y_IPV6ADDRESSES):
                    _ipv6Addresses.append(IRBIPPrefix.from_input(x))
            _operatingSystem = obj.get(Y_OPERATINGSYSTEM)
            _enabled = obj.get(Y_ENABLED)
            _operationalState = obj.get(Y_OPERATIONALSTATE)
            _lastChange = obj.get(Y_LASTCHANGE)
            return InterfaceStatus(
                nodeInterface=_nodeInterface,
                node=_node,
                ipv4Addresses=_ipv4Addresses,
                ipv6Addresses=_ipv6Addresses,
                operatingSystem=_operatingSystem,
                enabled=_enabled,
                operationalState=_operationalState,
                lastChange=_lastChange,
            )
        return None  # pragma: no cover


class IRBInterfaceStatus:
    def __init__(
        self,
        health: int | None = None,
        healthScoreReason: str | None = None,
        operationalState: str | None = None,
        lastChange: str | None = None,
        interfaces: list[InterfaceStatus] | None = None,
    ):
        self.health = health
        self.healthScoreReason = healthScoreReason
        self.operationalState = operationalState
        self.lastChange = lastChange
        self.interfaces = interfaces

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
        if self.interfaces is not None:
            _rval[Y_INTERFACES] = [x.to_input() for x in self.interfaces]
        return _rval

    @staticmethod
    def from_input(obj) -> 'IRBInterfaceStatus | None':
        if obj:
            _health = obj.get(Y_HEALTH)
            _healthScoreReason = obj.get(Y_HEALTHSCOREREASON)
            _operationalState = obj.get(Y_OPERATIONALSTATE)
            _lastChange = obj.get(Y_LASTCHANGE)
            _interfaces = []
            if obj.get(Y_INTERFACES) is not None:
                for x in obj.get(Y_INTERFACES):
                    _interfaces.append(InterfaceStatus.from_input(x))
            return IRBInterfaceStatus(
                health=_health,
                healthScoreReason=_healthScoreReason,
                operationalState=_operationalState,
                lastChange=_lastChange,
                interfaces=_interfaces,
            )
        return None  # pragma: no cover


class InterfaceInfo:
    def __init__(
        self,
        nodeInterface: str,
        node: str,
        ipv4Addresses: list[IRBIPPrefix] | None = None,
        ipv6Addresses: list[IRBIPPrefix] | None = None,
        operatingSystem: str | None = None,
    ):
        self.nodeInterface = nodeInterface
        self.node = node
        self.ipv4Addresses = ipv4Addresses
        self.ipv6Addresses = ipv6Addresses
        self.operatingSystem = operatingSystem

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.nodeInterface is not None:
            _rval[Y_NODEINTERFACE] = self.nodeInterface
        if self.node is not None:
            _rval[Y_NODE] = self.node
        if self.ipv4Addresses is not None:
            _rval[Y_IPV4ADDRESSES] = [x.to_input() for x in self.ipv4Addresses]
        if self.ipv6Addresses is not None:
            _rval[Y_IPV6ADDRESSES] = [x.to_input() for x in self.ipv6Addresses]
        if self.operatingSystem is not None:
            _rval[Y_OPERATINGSYSTEM] = self.operatingSystem
        return _rval

    @staticmethod
    def from_input(obj) -> 'InterfaceInfo | None':
        if obj:
            _nodeInterface = obj.get(Y_NODEINTERFACE)
            _node = obj.get(Y_NODE)
            _ipv4Addresses = []
            if obj.get(Y_IPV4ADDRESSES) is not None:
                for x in obj.get(Y_IPV4ADDRESSES):
                    _ipv4Addresses.append(IRBIPPrefix.from_input(x))
            _ipv6Addresses = []
            if obj.get(Y_IPV6ADDRESSES) is not None:
                for x in obj.get(Y_IPV6ADDRESSES):
                    _ipv6Addresses.append(IRBIPPrefix.from_input(x))
            _operatingSystem = obj.get(Y_OPERATINGSYSTEM)
            return InterfaceInfo(
                nodeInterface=_nodeInterface,
                node=_node,
                ipv4Addresses=_ipv4Addresses,
                ipv6Addresses=_ipv6Addresses,
                operatingSystem=_operatingSystem,
            )
        return None  # pragma: no cover


class IRBInterface:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: IRBInterfaceSpec | None = None,
        status: IRBInterfaceStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = IRBINTERFACE_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'IRBInterface | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = IRBInterfaceSpec.from_input(obj.get(Y_SPEC, None))
            _status = IRBInterfaceStatus.from_input(obj.get(Y_STATUS))
            return IRBInterface(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class IRBInterfaceList:
    def __init__(
        self,
        items: list[IRBInterface],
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
    def from_input(obj) -> 'IRBInterfaceList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return IRBInterfaceList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover
