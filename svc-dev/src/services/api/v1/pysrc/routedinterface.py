#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
from .bridgedomain import BFD
from .servicescommon import Egress, HostRoutes, IPv4Parameters, IPv6RouterAdvertisement, Ingress
from .vlan import SubInterfaceStatus

ENUM_ROUTEDINTERFACESPECLEARNUNSOLICITED_BOTH = 'BOTH'
ENUM_ROUTEDINTERFACESPECLEARNUNSOLICITED_GLOBAL = 'GLOBAL'
ENUM_ROUTEDINTERFACESPECLEARNUNSOLICITED_LINK_LOCAL = 'LINK-LOCAL'
ENUM_ROUTEDINTERFACESPECLEARNUNSOLICITED_NONE = 'NONE'

ENUM_ROUTEDINTERFACESPECUNNUMBERED_IPV6 = 'IPV6'
Y_DESCRIPTION = 'description'
Y_INTERFACE = 'interface'
Y_ROUTER = 'router'
Y_VLANID = 'vlanID'
Y_VLANPOOL = 'vlanPool'
Y_IPMTU = 'ipMTU'
Y_LEARNUNSOLICITED = 'learnUnsolicited'
Y_IPV4ADDRESSES = 'ipv4Addresses'
Y_IPV6ADDRESSES = 'ipv6Addresses'
Y_UNNUMBERED = 'unnumbered'
Y_IPV6ROUTERADVERTISEMENT = 'ipv6RouterAdvertisement'
Y_BFD = 'bfd'
Y_INGRESS = 'ingress'
Y_EGRESS = 'egress'
Y_L3PROXYARPND = 'l3ProxyARPND'
Y_ARPTIMEOUT = 'arpTimeout'
Y_IPV4PARAMETERS = 'ipv4Parameters'
Y_HOSTROUTEPOPULATE = 'hostRoutePopulate'
Y_PROXYARP = 'proxyARP'
Y_PROXYND = 'proxyND'
Y_HEALTH = 'health'
Y_HEALTHSCOREREASON = 'healthScoreReason'
Y_OPERATIONALSTATE = 'operationalState'
Y_LASTCHANGE = 'lastChange'
Y_INTERFACES = 'interfaces'
Y_IPPREFIX = 'ipPrefix'
Y_PRIMARY = 'primary'
# Package objects (GVK Schemas)
ROUTEDINTERFACE_SCHEMA = eda.Schema(group='services.eda.nokia.com', version='v1', kind='RoutedInterface')


class InterfaceIPPrefix:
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
    def from_input(obj) -> 'InterfaceIPPrefix | None':
        if obj:
            _ipPrefix = obj.get(Y_IPPREFIX)
            _primary = obj.get(Y_PRIMARY)
            return InterfaceIPPrefix(
                ipPrefix=_ipPrefix,
                primary=_primary,
            )
        return None  # pragma: no cover


class L3ProxyARPND:
    def __init__(
        self,
        proxyARP: bool | None = None,
        proxyND: bool | None = None,
    ):
        self.proxyARP = proxyARP
        self.proxyND = proxyND

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.proxyARP is not None:
            _rval[Y_PROXYARP] = self.proxyARP
        if self.proxyND is not None:
            _rval[Y_PROXYND] = self.proxyND
        return _rval

    @staticmethod
    def from_input(obj) -> 'L3ProxyARPND | None':
        if obj:
            _proxyARP = obj.get(Y_PROXYARP, False)
            _proxyND = obj.get(Y_PROXYND, False)
            return L3ProxyARPND(
                proxyARP=_proxyARP,
                proxyND=_proxyND,
            )
        return None  # pragma: no cover


class RoutedInterfaceSpec:
    def __init__(
        self,
        interface: str,
        router: str,
        description: str | None = None,
        vlanID: str | None = None,
        vlanPool: str | None = None,
        ipMTU: int | None = None,
        learnUnsolicited: str | None = None,
        ipv4Addresses: list[InterfaceIPPrefix] | None = None,
        ipv6Addresses: list[InterfaceIPPrefix] | None = None,
        unnumbered: str | None = None,
        ipv6RouterAdvertisement: IPv6RouterAdvertisement | None = None,
        bfd: BFD | None = None,
        ingress: Ingress | None = None,
        egress: Egress | None = None,
        l3ProxyARPND: L3ProxyARPND | None = None,
        arpTimeout: int | None = None,
        ipv4Parameters: IPv4Parameters | None = None,
        hostRoutePopulate: HostRoutes | None = None,
    ):
        self.interface = interface
        self.router = router
        self.description = description
        self.vlanID = vlanID
        self.vlanPool = vlanPool
        self.ipMTU = ipMTU
        self.learnUnsolicited = learnUnsolicited
        self.ipv4Addresses = ipv4Addresses
        self.ipv6Addresses = ipv6Addresses
        self.unnumbered = unnumbered
        self.ipv6RouterAdvertisement = ipv6RouterAdvertisement
        self.bfd = bfd
        self.ingress = ingress
        self.egress = egress
        self.l3ProxyARPND = l3ProxyARPND
        self.arpTimeout = arpTimeout
        self.ipv4Parameters = ipv4Parameters
        self.hostRoutePopulate = hostRoutePopulate

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.interface is not None:
            _rval[Y_INTERFACE] = self.interface
        if self.router is not None:
            _rval[Y_ROUTER] = self.router
        if self.description is not None:
            _rval[Y_DESCRIPTION] = self.description
        if self.vlanID is not None:
            _rval[Y_VLANID] = self.vlanID
        if self.vlanPool is not None:
            _rval[Y_VLANPOOL] = self.vlanPool
        if self.ipMTU is not None:
            _rval[Y_IPMTU] = self.ipMTU
        if self.learnUnsolicited is not None:
            _rval[Y_LEARNUNSOLICITED] = self.learnUnsolicited
        if self.ipv4Addresses is not None:
            _rval[Y_IPV4ADDRESSES] = [x.to_input() for x in self.ipv4Addresses]
        if self.ipv6Addresses is not None:
            _rval[Y_IPV6ADDRESSES] = [x.to_input() for x in self.ipv6Addresses]
        if self.unnumbered is not None:
            _rval[Y_UNNUMBERED] = self.unnumbered
        if self.ipv6RouterAdvertisement is not None:
            _rval[Y_IPV6ROUTERADVERTISEMENT] = self.ipv6RouterAdvertisement.to_input()
        if self.bfd is not None:
            _rval[Y_BFD] = self.bfd.to_input()
        if self.ingress is not None:
            _rval[Y_INGRESS] = self.ingress.to_input()
        if self.egress is not None:
            _rval[Y_EGRESS] = self.egress.to_input()
        if self.l3ProxyARPND is not None:
            _rval[Y_L3PROXYARPND] = self.l3ProxyARPND.to_input()
        if self.arpTimeout is not None:
            _rval[Y_ARPTIMEOUT] = self.arpTimeout
        if self.ipv4Parameters is not None:
            _rval[Y_IPV4PARAMETERS] = self.ipv4Parameters.to_input()
        if self.hostRoutePopulate is not None:
            _rval[Y_HOSTROUTEPOPULATE] = self.hostRoutePopulate.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'RoutedInterfaceSpec | None':
        if obj:
            _interface = obj.get(Y_INTERFACE)
            _router = obj.get(Y_ROUTER)
            _description = obj.get(Y_DESCRIPTION)
            _vlanID = obj.get(Y_VLANID, "pool")
            _vlanPool = obj.get(Y_VLANPOOL, "vlan-pool")
            _ipMTU = obj.get(Y_IPMTU, 1500)
            _learnUnsolicited = obj.get(Y_LEARNUNSOLICITED, "NONE")
            _ipv4Addresses = []
            if obj.get(Y_IPV4ADDRESSES) is not None:
                for x in obj.get(Y_IPV4ADDRESSES):
                    _ipv4Addresses.append(InterfaceIPPrefix.from_input(x))
            _ipv6Addresses = []
            if obj.get(Y_IPV6ADDRESSES) is not None:
                for x in obj.get(Y_IPV6ADDRESSES):
                    _ipv6Addresses.append(InterfaceIPPrefix.from_input(x))
            _unnumbered = obj.get(Y_UNNUMBERED)
            _ipv6RouterAdvertisement = IPv6RouterAdvertisement.from_input(obj.get(Y_IPV6ROUTERADVERTISEMENT))
            _bfd = BFD.from_input(obj.get(Y_BFD))
            _ingress = Ingress.from_input(obj.get(Y_INGRESS))
            _egress = Egress.from_input(obj.get(Y_EGRESS))
            _l3ProxyARPND = L3ProxyARPND.from_input(obj.get(Y_L3PROXYARPND))
            _arpTimeout = obj.get(Y_ARPTIMEOUT, 14400)
            _ipv4Parameters = IPv4Parameters.from_input(obj.get(Y_IPV4PARAMETERS))
            _hostRoutePopulate = HostRoutes.from_input(obj.get(Y_HOSTROUTEPOPULATE))
            return RoutedInterfaceSpec(
                interface=_interface,
                router=_router,
                description=_description,
                vlanID=_vlanID,
                vlanPool=_vlanPool,
                ipMTU=_ipMTU,
                learnUnsolicited=_learnUnsolicited,
                ipv4Addresses=_ipv4Addresses,
                ipv6Addresses=_ipv6Addresses,
                unnumbered=_unnumbered,
                ipv6RouterAdvertisement=_ipv6RouterAdvertisement,
                bfd=_bfd,
                ingress=_ingress,
                egress=_egress,
                l3ProxyARPND=_l3ProxyARPND,
                arpTimeout=_arpTimeout,
                ipv4Parameters=_ipv4Parameters,
                hostRoutePopulate=_hostRoutePopulate,
            )
        return None  # pragma: no cover


class RoutedInterfaceStatus:
    def __init__(
        self,
        health: int | None = None,
        healthScoreReason: str | None = None,
        operationalState: str | None = None,
        lastChange: str | None = None,
        interfaces: list[SubInterfaceStatus] | None = None,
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
    def from_input(obj) -> 'RoutedInterfaceStatus | None':
        if obj:
            _health = obj.get(Y_HEALTH)
            _healthScoreReason = obj.get(Y_HEALTHSCOREREASON)
            _operationalState = obj.get(Y_OPERATIONALSTATE)
            _lastChange = obj.get(Y_LASTCHANGE)
            _interfaces = []
            if obj.get(Y_INTERFACES) is not None:
                for x in obj.get(Y_INTERFACES):
                    _interfaces.append(SubInterfaceStatus.from_input(x))
            return RoutedInterfaceStatus(
                health=_health,
                healthScoreReason=_healthScoreReason,
                operationalState=_operationalState,
                lastChange=_lastChange,
                interfaces=_interfaces,
            )
        return None  # pragma: no cover


class RoutedInterface:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: RoutedInterfaceSpec | None = None,
        status: RoutedInterfaceStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = ROUTEDINTERFACE_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'RoutedInterface | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = RoutedInterfaceSpec.from_input(obj.get(Y_SPEC, None))
            _status = RoutedInterfaceStatus.from_input(obj.get(Y_STATUS))
            return RoutedInterface(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class RoutedInterfaceList:
    def __init__(
        self,
        items: list[RoutedInterface],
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
    def from_input(obj) -> 'RoutedInterfaceList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return RoutedInterfaceList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover
