#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
from .bgpcommon import AsPathOptions, IPV4Unicast, IPV6Unicast, LocalAS, PeerAS, SendDefaultRoute, Timers

ENUM_ROUTEREFLECTORCLIENTSPECINTERFACEKIND_ROUTEDINTERFACE = 'ROUTEDINTERFACE'
ENUM_ROUTEREFLECTORCLIENTSPECINTERFACEKIND_IRBINTERFACE = 'IRBINTERFACE'
Y_INTERFACEKIND = 'interfaceKind'
Y_INTERFACE = 'interface'
Y_BGPGROUP = 'bgpGroup'
Y_IPV4ROUTEREFLECTORSELECTOR = 'ipv4RouteReflectorSelector'
Y_IPV6ROUTEREFLECTORSELECTOR = 'ipv6RouteReflectorSelector'
Y_ROUTEREFLECTORIPS = 'routeReflectorIPs'
Y_IPV4UNICAST = 'ipv4Unicast'
Y_IPV6UNICAST = 'ipv6Unicast'
Y_EXPORTPOLICY = 'exportPolicy'
Y_IMPORTPOLICY = 'importPolicy'
Y_PEERAS = 'peerAS'
Y_LOCALAS = 'localAS'
Y_BFD = 'bfd'
Y_TIMERS = 'timers'
Y_GRSTALEROUTETIME = 'grStaleRouteTime'
Y_SENDCOMMUNITYLARGE = 'sendCommunityLarge'
Y_SENDCOMMUNITYSTANDARD = 'sendCommunityStandard'
Y_ASPATHOPTIONS = 'asPathOptions'
Y_SENDDEFAULTROUTE = 'sendDefaultRoute'
Y_KEYCHAIN = 'keychain'
Y_HEALTH = 'health'
Y_HEALTHSCOREREASON = 'healthScoreReason'
Y_OPERATIONALSTATE = 'operationalState'
Y_NUMROUTEREFLECTORCLIENTBGPPEERS = 'numRouteReflectorClientBGPPeers'
Y_NUMROUTEREFLECTORCLIENTBGPPEERSOPERDOWN = 'numRouteReflectorClientBGPPeersOperDown'
Y_OPERDOWNROUTEREFLECTORCLIENTPEERS = 'operDownRouteReflectorClientPeers'
Y_LASTCHANGE = 'lastChange'
# Package objects (GVK Schemas)
ROUTEREFLECTORCLIENT_SCHEMA = eda.Schema(group='protocols.eda.nokia.com', version='v1alpha1', kind='RouteReflectorClient')


class RouteReflectorClientSpec:
    def __init__(
        self,
        interfaceKind: str,
        interface: str,
        bgpGroup: str,
        ipv4RouteReflectorSelector: list[str] | None = None,
        ipv6RouteReflectorSelector: list[str] | None = None,
        routeReflectorIPs: list[str] | None = None,
        ipv4Unicast: IPV4Unicast | None = None,
        ipv6Unicast: IPV6Unicast | None = None,
        exportPolicy: list[str] | None = None,
        importPolicy: list[str] | None = None,
        peerAS: PeerAS | None = None,
        localAS: LocalAS | None = None,
        bfd: bool | None = None,
        timers: Timers | None = None,
        grStaleRouteTime: int | None = None,
        sendCommunityLarge: bool | None = None,
        sendCommunityStandard: bool | None = None,
        asPathOptions: AsPathOptions | None = None,
        sendDefaultRoute: SendDefaultRoute | None = None,
        keychain: str | None = None,
    ):
        self.interfaceKind = interfaceKind
        self.interface = interface
        self.bgpGroup = bgpGroup
        self.ipv4RouteReflectorSelector = ipv4RouteReflectorSelector
        self.ipv6RouteReflectorSelector = ipv6RouteReflectorSelector
        self.routeReflectorIPs = routeReflectorIPs
        self.ipv4Unicast = ipv4Unicast
        self.ipv6Unicast = ipv6Unicast
        self.exportPolicy = exportPolicy
        self.importPolicy = importPolicy
        self.peerAS = peerAS
        self.localAS = localAS
        self.bfd = bfd
        self.timers = timers
        self.grStaleRouteTime = grStaleRouteTime
        self.sendCommunityLarge = sendCommunityLarge
        self.sendCommunityStandard = sendCommunityStandard
        self.asPathOptions = asPathOptions
        self.sendDefaultRoute = sendDefaultRoute
        self.keychain = keychain

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.interfaceKind is not None:
            _rval[Y_INTERFACEKIND] = self.interfaceKind
        if self.interface is not None:
            _rval[Y_INTERFACE] = self.interface
        if self.bgpGroup is not None:
            _rval[Y_BGPGROUP] = self.bgpGroup
        if self.ipv4RouteReflectorSelector is not None:
            _rval[Y_IPV4ROUTEREFLECTORSELECTOR] = self.ipv4RouteReflectorSelector
        if self.ipv6RouteReflectorSelector is not None:
            _rval[Y_IPV6ROUTEREFLECTORSELECTOR] = self.ipv6RouteReflectorSelector
        if self.routeReflectorIPs is not None:
            _rval[Y_ROUTEREFLECTORIPS] = self.routeReflectorIPs
        if self.ipv4Unicast is not None:
            _rval[Y_IPV4UNICAST] = self.ipv4Unicast.to_input()
        if self.ipv6Unicast is not None:
            _rval[Y_IPV6UNICAST] = self.ipv6Unicast.to_input()
        if self.exportPolicy is not None:
            _rval[Y_EXPORTPOLICY] = self.exportPolicy
        if self.importPolicy is not None:
            _rval[Y_IMPORTPOLICY] = self.importPolicy
        if self.peerAS is not None:
            _rval[Y_PEERAS] = self.peerAS.to_input()
        if self.localAS is not None:
            _rval[Y_LOCALAS] = self.localAS.to_input()
        if self.bfd is not None:
            _rval[Y_BFD] = self.bfd
        if self.timers is not None:
            _rval[Y_TIMERS] = self.timers.to_input()
        if self.grStaleRouteTime is not None:
            _rval[Y_GRSTALEROUTETIME] = self.grStaleRouteTime
        if self.sendCommunityLarge is not None:
            _rval[Y_SENDCOMMUNITYLARGE] = self.sendCommunityLarge
        if self.sendCommunityStandard is not None:
            _rval[Y_SENDCOMMUNITYSTANDARD] = self.sendCommunityStandard
        if self.asPathOptions is not None:
            _rval[Y_ASPATHOPTIONS] = self.asPathOptions.to_input()
        if self.sendDefaultRoute is not None:
            _rval[Y_SENDDEFAULTROUTE] = self.sendDefaultRoute.to_input()
        if self.keychain is not None:
            _rval[Y_KEYCHAIN] = self.keychain
        return _rval

    @staticmethod
    def from_input(obj) -> 'RouteReflectorClientSpec | None':
        if obj:
            _interfaceKind = obj.get(Y_INTERFACEKIND)
            _interface = obj.get(Y_INTERFACE)
            _bgpGroup = obj.get(Y_BGPGROUP)
            _ipv4RouteReflectorSelector = obj.get(Y_IPV4ROUTEREFLECTORSELECTOR)
            _ipv6RouteReflectorSelector = obj.get(Y_IPV6ROUTEREFLECTORSELECTOR)
            _routeReflectorIPs = obj.get(Y_ROUTEREFLECTORIPS)
            _ipv4Unicast = IPV4Unicast.from_input(obj.get(Y_IPV4UNICAST))
            _ipv6Unicast = IPV6Unicast.from_input(obj.get(Y_IPV6UNICAST))
            _exportPolicy = obj.get(Y_EXPORTPOLICY)
            _importPolicy = obj.get(Y_IMPORTPOLICY)
            _peerAS = PeerAS.from_input(obj.get(Y_PEERAS))
            _localAS = LocalAS.from_input(obj.get(Y_LOCALAS))
            _bfd = obj.get(Y_BFD)
            _timers = Timers.from_input(obj.get(Y_TIMERS))
            _grStaleRouteTime = obj.get(Y_GRSTALEROUTETIME)
            _sendCommunityLarge = obj.get(Y_SENDCOMMUNITYLARGE)
            _sendCommunityStandard = obj.get(Y_SENDCOMMUNITYSTANDARD)
            _asPathOptions = AsPathOptions.from_input(obj.get(Y_ASPATHOPTIONS))
            _sendDefaultRoute = SendDefaultRoute.from_input(obj.get(Y_SENDDEFAULTROUTE))
            _keychain = obj.get(Y_KEYCHAIN)
            return RouteReflectorClientSpec(
                interfaceKind=_interfaceKind,
                interface=_interface,
                bgpGroup=_bgpGroup,
                ipv4RouteReflectorSelector=_ipv4RouteReflectorSelector,
                ipv6RouteReflectorSelector=_ipv6RouteReflectorSelector,
                routeReflectorIPs=_routeReflectorIPs,
                ipv4Unicast=_ipv4Unicast,
                ipv6Unicast=_ipv6Unicast,
                exportPolicy=_exportPolicy,
                importPolicy=_importPolicy,
                peerAS=_peerAS,
                localAS=_localAS,
                bfd=_bfd,
                timers=_timers,
                grStaleRouteTime=_grStaleRouteTime,
                sendCommunityLarge=_sendCommunityLarge,
                sendCommunityStandard=_sendCommunityStandard,
                asPathOptions=_asPathOptions,
                sendDefaultRoute=_sendDefaultRoute,
                keychain=_keychain,
            )
        return None  # pragma: no cover


class RouteReflectorClientStatus:
    def __init__(
        self,
        health: int | None = None,
        healthScoreReason: str | None = None,
        operationalState: str | None = None,
        numRouteReflectorClientBGPPeers: int | None = None,
        numRouteReflectorClientBGPPeersOperDown: int | None = None,
        operDownRouteReflectorClientPeers: list[str] | None = None,
        lastChange: str | None = None,
    ):
        self.health = health
        self.healthScoreReason = healthScoreReason
        self.operationalState = operationalState
        self.numRouteReflectorClientBGPPeers = numRouteReflectorClientBGPPeers
        self.numRouteReflectorClientBGPPeersOperDown = numRouteReflectorClientBGPPeersOperDown
        self.operDownRouteReflectorClientPeers = operDownRouteReflectorClientPeers
        self.lastChange = lastChange

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.health is not None:
            _rval[Y_HEALTH] = self.health
        if self.healthScoreReason is not None:
            _rval[Y_HEALTHSCOREREASON] = self.healthScoreReason
        if self.operationalState is not None:
            _rval[Y_OPERATIONALSTATE] = self.operationalState
        if self.numRouteReflectorClientBGPPeers is not None:
            _rval[Y_NUMROUTEREFLECTORCLIENTBGPPEERS] = self.numRouteReflectorClientBGPPeers
        if self.numRouteReflectorClientBGPPeersOperDown is not None:
            _rval[Y_NUMROUTEREFLECTORCLIENTBGPPEERSOPERDOWN] = self.numRouteReflectorClientBGPPeersOperDown
        if self.operDownRouteReflectorClientPeers is not None:
            _rval[Y_OPERDOWNROUTEREFLECTORCLIENTPEERS] = self.operDownRouteReflectorClientPeers
        if self.lastChange is not None:
            _rval[Y_LASTCHANGE] = self.lastChange
        return _rval

    @staticmethod
    def from_input(obj) -> 'RouteReflectorClientStatus | None':
        if obj:
            _health = obj.get(Y_HEALTH)
            _healthScoreReason = obj.get(Y_HEALTHSCOREREASON)
            _operationalState = obj.get(Y_OPERATIONALSTATE)
            _numRouteReflectorClientBGPPeers = obj.get(Y_NUMROUTEREFLECTORCLIENTBGPPEERS)
            _numRouteReflectorClientBGPPeersOperDown = obj.get(Y_NUMROUTEREFLECTORCLIENTBGPPEERSOPERDOWN)
            _operDownRouteReflectorClientPeers = obj.get(Y_OPERDOWNROUTEREFLECTORCLIENTPEERS)
            _lastChange = obj.get(Y_LASTCHANGE)
            return RouteReflectorClientStatus(
                health=_health,
                healthScoreReason=_healthScoreReason,
                operationalState=_operationalState,
                numRouteReflectorClientBGPPeers=_numRouteReflectorClientBGPPeers,
                numRouteReflectorClientBGPPeersOperDown=_numRouteReflectorClientBGPPeersOperDown,
                operDownRouteReflectorClientPeers=_operDownRouteReflectorClientPeers,
                lastChange=_lastChange,
            )
        return None  # pragma: no cover


class RouteReflectorClient:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: RouteReflectorClientSpec | None = None,
        status: RouteReflectorClientStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = ROUTEREFLECTORCLIENT_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'RouteReflectorClient | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = RouteReflectorClientSpec.from_input(obj.get(Y_SPEC, None))
            _status = RouteReflectorClientStatus.from_input(obj.get(Y_STATUS))
            return RouteReflectorClient(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class RouteReflectorClientList:
    def __init__(
        self,
        items: list[RouteReflectorClient],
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
    def from_input(obj) -> 'RouteReflectorClientList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return RouteReflectorClientList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover
