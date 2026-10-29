#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
from .bgpcommon import AsPathOptions, IPV4Unicast, IPV6Unicast, L2VPNEVPN, LocalAS, PeerAS, RTC, SendDefaultRoute, Timers

ENUM_DEFAULTBGPPEERSPECINTERFACEKIND_DEFAULTINTERFACE = 'DEFAULTINTERFACE'
ENUM_DEFAULTBGPPEERSPECINTERFACEKIND_SYSTEMINTERFACE = 'SYSTEMINTERFACE'

ENUM_DEFAULTBGPPEERSPECPEERINTERFACEKIND_DEFAULTINTERFACE = 'DEFAULTINTERFACE'
ENUM_DEFAULTBGPPEERSPECPEERINTERFACEKIND_SYSTEMINTERFACE = 'SYSTEMINTERFACE'
Y_DESCRIPTION = 'description'
Y_INTERFACEKIND = 'interfaceKind'
Y_INTERFACE = 'interface'
Y_GROUP = 'group'
Y_PEERIP = 'peerIP'
Y_DYNAMICNEIGHBOR = 'dynamicNeighbor'
Y_DYNAMICNEIGHBORALLOWEDPEERAS = 'dynamicNeighborAllowedPeerAS'
Y_PEERINTERFACEKIND = 'peerInterfaceKind'
Y_PEERINTERFACE = 'peerInterface'
Y_L2VPNEVPN = 'l2VPNEVPN'
Y_RTC = 'rtc'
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
Y_CLUSTERID = 'clusterID'
Y_LOCALPREFERENCE = 'localPreference'
Y_MULTIHOPMAXHOP = 'multiHopMaxHop'
Y_NEXTHOPSELF = 'nextHopSelf'
Y_CLIENT = 'client'
Y_HEALTH = 'health'
Y_HEALTHSCOREREASON = 'healthScoreReason'
Y_OPERATIONALSTATE = 'operationalState'
Y_LASTCHANGE = 'lastChange'
Y_SESSIONSTATE = 'sessionState'
Y_LASTSTATE = 'lastState'
Y_LASTEVENT = 'lastEvent'
Y_NEGOTIATEDHOLDTIME = 'negotiatedHoldTime'
Y_NEGOTIATEDKEEPALIVEINTERVAL = 'negotiatedKeepaliveInterval'
Y_UNDERMAINTENANCE = 'underMaintenance'
Y_ENABLED = 'enabled'
# Package objects (GVK Schemas)
DEFAULTBGPPEER_SCHEMA = eda.Schema(group='protocols.eda.nokia.com', version='v1', kind='DefaultBGPPeer')


class DefaultBGPPeerSpec:
    def __init__(
        self,
        interfaceKind: str,
        interface: str,
        group: str,
        description: str | None = None,
        peerIP: str | None = None,
        dynamicNeighbor: bool | None = None,
        dynamicNeighborAllowedPeerAS: list[int] | None = None,
        peerInterfaceKind: str | None = None,
        peerInterface: str | None = None,
        l2VPNEVPN: L2VPNEVPN | None = None,
        rtc: RTC | None = None,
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
        clusterID: str | None = None,
        localPreference: int | None = None,
        multiHopMaxHop: int | None = None,
        nextHopSelf: bool | None = None,
        client: bool | None = None,
    ):
        self.interfaceKind = interfaceKind
        self.interface = interface
        self.group = group
        self.description = description
        self.peerIP = peerIP
        self.dynamicNeighbor = dynamicNeighbor
        self.dynamicNeighborAllowedPeerAS = dynamicNeighborAllowedPeerAS
        self.peerInterfaceKind = peerInterfaceKind
        self.peerInterface = peerInterface
        self.l2VPNEVPN = l2VPNEVPN
        self.rtc = rtc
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
        self.clusterID = clusterID
        self.localPreference = localPreference
        self.multiHopMaxHop = multiHopMaxHop
        self.nextHopSelf = nextHopSelf
        self.client = client

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.interfaceKind is not None:
            _rval[Y_INTERFACEKIND] = self.interfaceKind
        if self.interface is not None:
            _rval[Y_INTERFACE] = self.interface
        if self.group is not None:
            _rval[Y_GROUP] = self.group
        if self.description is not None:
            _rval[Y_DESCRIPTION] = self.description
        if self.peerIP is not None:
            _rval[Y_PEERIP] = self.peerIP
        if self.dynamicNeighbor is not None:
            _rval[Y_DYNAMICNEIGHBOR] = self.dynamicNeighbor
        if self.dynamicNeighborAllowedPeerAS is not None:
            _rval[Y_DYNAMICNEIGHBORALLOWEDPEERAS] = self.dynamicNeighborAllowedPeerAS
        if self.peerInterfaceKind is not None:
            _rval[Y_PEERINTERFACEKIND] = self.peerInterfaceKind
        if self.peerInterface is not None:
            _rval[Y_PEERINTERFACE] = self.peerInterface
        if self.l2VPNEVPN is not None:
            _rval[Y_L2VPNEVPN] = self.l2VPNEVPN.to_input()
        if self.rtc is not None:
            _rval[Y_RTC] = self.rtc.to_input()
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
        if self.clusterID is not None:
            _rval[Y_CLUSTERID] = self.clusterID
        if self.localPreference is not None:
            _rval[Y_LOCALPREFERENCE] = self.localPreference
        if self.multiHopMaxHop is not None:
            _rval[Y_MULTIHOPMAXHOP] = self.multiHopMaxHop
        if self.nextHopSelf is not None:
            _rval[Y_NEXTHOPSELF] = self.nextHopSelf
        if self.client is not None:
            _rval[Y_CLIENT] = self.client
        return _rval

    @staticmethod
    def from_input(obj) -> 'DefaultBGPPeerSpec | None':
        if obj:
            _interfaceKind = obj.get(Y_INTERFACEKIND)
            _interface = obj.get(Y_INTERFACE)
            _group = obj.get(Y_GROUP)
            _description = obj.get(Y_DESCRIPTION)
            _peerIP = obj.get(Y_PEERIP)
            _dynamicNeighbor = obj.get(Y_DYNAMICNEIGHBOR, False)
            _dynamicNeighborAllowedPeerAS = obj.get(Y_DYNAMICNEIGHBORALLOWEDPEERAS)
            _peerInterfaceKind = obj.get(Y_PEERINTERFACEKIND)
            _peerInterface = obj.get(Y_PEERINTERFACE)
            _l2VPNEVPN = L2VPNEVPN.from_input(obj.get(Y_L2VPNEVPN))
            _rtc = RTC.from_input(obj.get(Y_RTC))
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
            _clusterID = obj.get(Y_CLUSTERID)
            _localPreference = obj.get(Y_LOCALPREFERENCE)
            _multiHopMaxHop = obj.get(Y_MULTIHOPMAXHOP)
            _nextHopSelf = obj.get(Y_NEXTHOPSELF)
            _client = obj.get(Y_CLIENT)
            return DefaultBGPPeerSpec(
                interfaceKind=_interfaceKind,
                interface=_interface,
                group=_group,
                description=_description,
                peerIP=_peerIP,
                dynamicNeighbor=_dynamicNeighbor,
                dynamicNeighborAllowedPeerAS=_dynamicNeighborAllowedPeerAS,
                peerInterfaceKind=_peerInterfaceKind,
                peerInterface=_peerInterface,
                l2VPNEVPN=_l2VPNEVPN,
                rtc=_rtc,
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
                clusterID=_clusterID,
                localPreference=_localPreference,
                multiHopMaxHop=_multiHopMaxHop,
                nextHopSelf=_nextHopSelf,
                client=_client,
            )
        return None  # pragma: no cover


class DefaultBGPPeerStatus:
    def __init__(
        self,
        health: int | None = None,
        healthScoreReason: str | None = None,
        operationalState: str | None = None,
        lastChange: str | None = None,
        sessionState: str | None = None,
        peerAS: int | None = None,
        lastState: str | None = None,
        lastEvent: str | None = None,
        negotiatedHoldTime: int | None = None,
        negotiatedKeepaliveInterval: int | None = None,
        underMaintenance: bool | None = None,
        enabled: bool | None = None,
    ):
        self.health = health
        self.healthScoreReason = healthScoreReason
        self.operationalState = operationalState
        self.lastChange = lastChange
        self.sessionState = sessionState
        self.peerAS = peerAS
        self.lastState = lastState
        self.lastEvent = lastEvent
        self.negotiatedHoldTime = negotiatedHoldTime
        self.negotiatedKeepaliveInterval = negotiatedKeepaliveInterval
        self.underMaintenance = underMaintenance
        self.enabled = enabled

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
        if self.sessionState is not None:
            _rval[Y_SESSIONSTATE] = self.sessionState
        if self.peerAS is not None:
            _rval[Y_PEERAS] = self.peerAS
        if self.lastState is not None:
            _rval[Y_LASTSTATE] = self.lastState
        if self.lastEvent is not None:
            _rval[Y_LASTEVENT] = self.lastEvent
        if self.negotiatedHoldTime is not None:
            _rval[Y_NEGOTIATEDHOLDTIME] = self.negotiatedHoldTime
        if self.negotiatedKeepaliveInterval is not None:
            _rval[Y_NEGOTIATEDKEEPALIVEINTERVAL] = self.negotiatedKeepaliveInterval
        if self.underMaintenance is not None:
            _rval[Y_UNDERMAINTENANCE] = self.underMaintenance
        if self.enabled is not None:
            _rval[Y_ENABLED] = self.enabled
        return _rval

    @staticmethod
    def from_input(obj) -> 'DefaultBGPPeerStatus | None':
        if obj:
            _health = obj.get(Y_HEALTH)
            _healthScoreReason = obj.get(Y_HEALTHSCOREREASON)
            _operationalState = obj.get(Y_OPERATIONALSTATE)
            _lastChange = obj.get(Y_LASTCHANGE)
            _sessionState = obj.get(Y_SESSIONSTATE)
            _peerAS = obj.get(Y_PEERAS)
            _lastState = obj.get(Y_LASTSTATE)
            _lastEvent = obj.get(Y_LASTEVENT)
            _negotiatedHoldTime = obj.get(Y_NEGOTIATEDHOLDTIME)
            _negotiatedKeepaliveInterval = obj.get(Y_NEGOTIATEDKEEPALIVEINTERVAL)
            _underMaintenance = obj.get(Y_UNDERMAINTENANCE)
            _enabled = obj.get(Y_ENABLED)
            return DefaultBGPPeerStatus(
                health=_health,
                healthScoreReason=_healthScoreReason,
                operationalState=_operationalState,
                lastChange=_lastChange,
                sessionState=_sessionState,
                peerAS=_peerAS,
                lastState=_lastState,
                lastEvent=_lastEvent,
                negotiatedHoldTime=_negotiatedHoldTime,
                negotiatedKeepaliveInterval=_negotiatedKeepaliveInterval,
                underMaintenance=_underMaintenance,
                enabled=_enabled,
            )
        return None  # pragma: no cover


class DefaultBGPPeer:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: DefaultBGPPeerSpec | None = None,
        status: DefaultBGPPeerStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = DEFAULTBGPPEER_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'DefaultBGPPeer | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = DefaultBGPPeerSpec.from_input(obj.get(Y_SPEC, None))
            _status = DefaultBGPPeerStatus.from_input(obj.get(Y_STATUS))
            return DefaultBGPPeer(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class DefaultBGPPeerList:
    def __init__(
        self,
        items: list[DefaultBGPPeer],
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
    def from_input(obj) -> 'DefaultBGPPeerList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return DefaultBGPPeerList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover
