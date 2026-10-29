#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *

ENUM_ROUTERSPECTYPE_SIMPLE = 'SIMPLE'
ENUM_ROUTERSPECTYPE_EVPNVXLAN = 'EVPNVXLAN'
Y_CONFIGUREDNAME = 'configuredName'
Y_TYPE = 'type'
Y_DESCRIPTION = 'description'
Y_ROUTERID = 'routerID'
Y_VNI = 'vni'
Y_VNIPOOL = 'vniPool'
Y_EVI = 'evi'
Y_EVIPOOL = 'eviPool'
Y_IMPORTTARGET = 'importTarget'
Y_EXPORTTARGET = 'exportTarget'
Y_TUNNELINDEXPOOL = 'tunnelIndexPool'
Y_BGP = 'bgp'
Y_ROUTELEAKING = 'routeLeaking'
Y_IPLOADBALANCING = 'ipLoadBalancing'
Y_NODESELECTOR = 'nodeSelector'
Y_ECMP = 'ecmp'
Y_PREFIX = 'prefix'
Y_HASHBUCKETSPERPATH = 'hashBucketsPerPath'
Y_MAXECMP = 'maxECMP'
Y_IMPORTPOLICY = 'importPolicy'
Y_EXPORTPOLICY = 'exportPolicy'
Y_ENABLED = 'enabled'
Y_AUTONOMOUSSYSTEM = 'autonomousSystem'
Y_IPV4UNICAST = 'ipv4Unicast'
Y_IPV6UNICAST = 'ipv6Unicast'
Y_RAPIDWITHDRAWL = 'rapidWithdrawl'
Y_WAITFORFIBINSTALL = 'waitForFIBInstall'
Y_MINWAITTOADVERTISE = 'minWaitToAdvertise'
Y_IBGPPREFERENCE = 'ibgpPreference'
Y_EBGPPREFERENCE = 'ebgpPreference'
Y_KEYCHAIN = 'keychain'
Y_IPALIASNEXTHOPS = 'ipAliasNexthops'
Y_NEXTHOP = 'nextHop'
Y_PREFERREDACTIVENODE = 'preferredActiveNode'
Y_ESI = 'esi'
Y_ADVERTISEIPV6NEXTHOPS = 'advertiseIPV6NextHops'
Y_RECEIVEIPV6NEXTHOPS = 'receiveIPV6NextHops'
Y_MULTIPATH = 'multipath'
Y_MAXALLOWEDPATHS = 'maxAllowedPaths'
Y_ALLOWMULTIPLEAS = 'allowMultipleAS'
Y_HEALTH = 'health'
Y_HEALTHSCOREREASON = 'healthScoreReason'
Y_OPERATIONALSTATE = 'operationalState'
Y_LASTCHANGE = 'lastChange'
Y_TUNNELINDEX = 'tunnelIndex'
Y_NUMNODES = 'numNodes'
Y_NODES = 'nodes'
Y_ROUTEDINTERFACES = 'routedInterfaces'
Y_IRBINTERFACES = 'irbInterfaces'
Y_BGPPEERS = 'bgpPeers'
Y_OSPFINSTANCES = 'ospfInstances'
Y_VERSION = 'version'
Y_AREAS = 'areas'
Y_ID = 'id'
Y_INTERFACES = 'interfaces'
# Package objects (GVK Schemas)
ROUTER_SCHEMA = eda.Schema(group='services.eda.nokia.com', version='v1', kind='Router')


class IPAliasNexthop:
    def __init__(
        self,
        nextHop: str,
        preferredActiveNode: str | None = None,
        esi: str | None = None,
    ):
        self.nextHop = nextHop
        self.preferredActiveNode = preferredActiveNode
        self.esi = esi

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.nextHop is not None:
            _rval[Y_NEXTHOP] = self.nextHop
        if self.preferredActiveNode is not None:
            _rval[Y_PREFERREDACTIVENODE] = self.preferredActiveNode
        if self.esi is not None:
            _rval[Y_ESI] = self.esi
        return _rval

    @staticmethod
    def from_input(obj) -> 'IPAliasNexthop | None':
        if obj:
            _nextHop = obj.get(Y_NEXTHOP)
            _preferredActiveNode = obj.get(Y_PREFERREDACTIVENODE)
            _esi = obj.get(Y_ESI, "auto")
            return IPAliasNexthop(
                nextHop=_nextHop,
                preferredActiveNode=_preferredActiveNode,
                esi=_esi,
            )
        return None  # pragma: no cover


class Multipath:
    def __init__(
        self,
        maxAllowedPaths: int,
        allowMultipleAS: bool,
    ):
        self.maxAllowedPaths = maxAllowedPaths
        self.allowMultipleAS = allowMultipleAS

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.maxAllowedPaths is not None:
            _rval[Y_MAXALLOWEDPATHS] = self.maxAllowedPaths
        if self.allowMultipleAS is not None:
            _rval[Y_ALLOWMULTIPLEAS] = self.allowMultipleAS
        return _rval

    @staticmethod
    def from_input(obj) -> 'Multipath | None':
        if obj:
            _maxAllowedPaths = obj.get(Y_MAXALLOWEDPATHS)
            _allowMultipleAS = obj.get(Y_ALLOWMULTIPLEAS, True)
            return Multipath(
                maxAllowedPaths=_maxAllowedPaths,
                allowMultipleAS=_allowMultipleAS,
            )
        return None  # pragma: no cover


class IPV4Unicast:
    def __init__(
        self,
        enabled: bool,
        advertiseIPV6NextHops: bool | None = None,
        receiveIPV6NextHops: bool | None = None,
        multipath: Multipath | None = None,
    ):
        self.enabled = enabled
        self.advertiseIPV6NextHops = advertiseIPV6NextHops
        self.receiveIPV6NextHops = receiveIPV6NextHops
        self.multipath = multipath

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.enabled is not None:
            _rval[Y_ENABLED] = self.enabled
        if self.advertiseIPV6NextHops is not None:
            _rval[Y_ADVERTISEIPV6NEXTHOPS] = self.advertiseIPV6NextHops
        if self.receiveIPV6NextHops is not None:
            _rval[Y_RECEIVEIPV6NEXTHOPS] = self.receiveIPV6NextHops
        if self.multipath is not None:
            _rval[Y_MULTIPATH] = self.multipath.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'IPV4Unicast | None':
        if obj:
            _enabled = obj.get(Y_ENABLED, False)
            _advertiseIPV6NextHops = obj.get(Y_ADVERTISEIPV6NEXTHOPS)
            _receiveIPV6NextHops = obj.get(Y_RECEIVEIPV6NEXTHOPS)
            _multipath = Multipath.from_input(obj.get(Y_MULTIPATH))
            return IPV4Unicast(
                enabled=_enabled,
                advertiseIPV6NextHops=_advertiseIPV6NextHops,
                receiveIPV6NextHops=_receiveIPV6NextHops,
                multipath=_multipath,
            )
        return None  # pragma: no cover


class IPV6Unicast:
    def __init__(
        self,
        enabled: bool,
        multipath: Multipath | None = None,
    ):
        self.enabled = enabled
        self.multipath = multipath

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.enabled is not None:
            _rval[Y_ENABLED] = self.enabled
        if self.multipath is not None:
            _rval[Y_MULTIPATH] = self.multipath.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'IPV6Unicast | None':
        if obj:
            _enabled = obj.get(Y_ENABLED, False)
            _multipath = Multipath.from_input(obj.get(Y_MULTIPATH))
            return IPV6Unicast(
                enabled=_enabled,
                multipath=_multipath,
            )
        return None  # pragma: no cover


class BGP:
    def __init__(
        self,
        enabled: bool | None = None,
        autonomousSystem: int | None = None,
        ipv4Unicast: IPV4Unicast | None = None,
        ipv6Unicast: IPV6Unicast | None = None,
        exportPolicy: list[str] | None = None,
        importPolicy: list[str] | None = None,
        rapidWithdrawl: bool | None = None,
        waitForFIBInstall: bool | None = None,
        minWaitToAdvertise: int | None = None,
        ibgpPreference: int | None = None,
        ebgpPreference: int | None = None,
        keychain: str | None = None,
        ipAliasNexthops: list[IPAliasNexthop] | None = None,
    ):
        self.enabled = enabled
        self.autonomousSystem = autonomousSystem
        self.ipv4Unicast = ipv4Unicast
        self.ipv6Unicast = ipv6Unicast
        self.exportPolicy = exportPolicy
        self.importPolicy = importPolicy
        self.rapidWithdrawl = rapidWithdrawl
        self.waitForFIBInstall = waitForFIBInstall
        self.minWaitToAdvertise = minWaitToAdvertise
        self.ibgpPreference = ibgpPreference
        self.ebgpPreference = ebgpPreference
        self.keychain = keychain
        self.ipAliasNexthops = ipAliasNexthops

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.enabled is not None:
            _rval[Y_ENABLED] = self.enabled
        if self.autonomousSystem is not None:
            _rval[Y_AUTONOMOUSSYSTEM] = self.autonomousSystem
        if self.ipv4Unicast is not None:
            _rval[Y_IPV4UNICAST] = self.ipv4Unicast.to_input()
        if self.ipv6Unicast is not None:
            _rval[Y_IPV6UNICAST] = self.ipv6Unicast.to_input()
        if self.exportPolicy is not None:
            _rval[Y_EXPORTPOLICY] = self.exportPolicy
        if self.importPolicy is not None:
            _rval[Y_IMPORTPOLICY] = self.importPolicy
        if self.rapidWithdrawl is not None:
            _rval[Y_RAPIDWITHDRAWL] = self.rapidWithdrawl
        if self.waitForFIBInstall is not None:
            _rval[Y_WAITFORFIBINSTALL] = self.waitForFIBInstall
        if self.minWaitToAdvertise is not None:
            _rval[Y_MINWAITTOADVERTISE] = self.minWaitToAdvertise
        if self.ibgpPreference is not None:
            _rval[Y_IBGPPREFERENCE] = self.ibgpPreference
        if self.ebgpPreference is not None:
            _rval[Y_EBGPPREFERENCE] = self.ebgpPreference
        if self.keychain is not None:
            _rval[Y_KEYCHAIN] = self.keychain
        if self.ipAliasNexthops is not None:
            _rval[Y_IPALIASNEXTHOPS] = [x.to_input() for x in self.ipAliasNexthops]
        return _rval

    @staticmethod
    def from_input(obj) -> 'BGP | None':
        if obj:
            _enabled = obj.get(Y_ENABLED, False)
            _autonomousSystem = obj.get(Y_AUTONOMOUSSYSTEM)
            _ipv4Unicast = IPV4Unicast.from_input(obj.get(Y_IPV4UNICAST))
            _ipv6Unicast = IPV6Unicast.from_input(obj.get(Y_IPV6UNICAST))
            _exportPolicy = obj.get(Y_EXPORTPOLICY)
            _importPolicy = obj.get(Y_IMPORTPOLICY)
            _rapidWithdrawl = obj.get(Y_RAPIDWITHDRAWL, True)
            _waitForFIBInstall = obj.get(Y_WAITFORFIBINSTALL, False)
            _minWaitToAdvertise = obj.get(Y_MINWAITTOADVERTISE, 0)
            _ibgpPreference = obj.get(Y_IBGPPREFERENCE, 170)
            _ebgpPreference = obj.get(Y_EBGPPREFERENCE, 170)
            _keychain = obj.get(Y_KEYCHAIN)
            _ipAliasNexthops = []
            if obj.get(Y_IPALIASNEXTHOPS) is not None:
                for x in obj.get(Y_IPALIASNEXTHOPS):
                    _ipAliasNexthops.append(IPAliasNexthop.from_input(x))
            return BGP(
                enabled=_enabled,
                autonomousSystem=_autonomousSystem,
                ipv4Unicast=_ipv4Unicast,
                ipv6Unicast=_ipv6Unicast,
                exportPolicy=_exportPolicy,
                importPolicy=_importPolicy,
                rapidWithdrawl=_rapidWithdrawl,
                waitForFIBInstall=_waitForFIBInstall,
                minWaitToAdvertise=_minWaitToAdvertise,
                ibgpPreference=_ibgpPreference,
                ebgpPreference=_ebgpPreference,
                keychain=_keychain,
                ipAliasNexthops=_ipAliasNexthops,
            )
        return None  # pragma: no cover


class ResilientHashPrefix:
    def __init__(
        self,
        prefix: str,
        hashBucketsPerPath: int | None = None,
        maxECMP: int | None = None,
    ):
        self.prefix = prefix
        self.hashBucketsPerPath = hashBucketsPerPath
        self.maxECMP = maxECMP

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.prefix is not None:
            _rval[Y_PREFIX] = self.prefix
        if self.hashBucketsPerPath is not None:
            _rval[Y_HASHBUCKETSPERPATH] = self.hashBucketsPerPath
        if self.maxECMP is not None:
            _rval[Y_MAXECMP] = self.maxECMP
        return _rval

    @staticmethod
    def from_input(obj) -> 'ResilientHashPrefix | None':
        if obj:
            _prefix = obj.get(Y_PREFIX)
            _hashBucketsPerPath = obj.get(Y_HASHBUCKETSPERPATH, 1)
            _maxECMP = obj.get(Y_MAXECMP, 1)
            return ResilientHashPrefix(
                prefix=_prefix,
                hashBucketsPerPath=_hashBucketsPerPath,
                maxECMP=_maxECMP,
            )
        return None  # pragma: no cover


class IpLoadBalancing:
    def __init__(
        self,
        prefix: list[ResilientHashPrefix] | None = None,
    ):
        self.prefix = prefix

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.prefix is not None:
            _rval[Y_PREFIX] = [x.to_input() for x in self.prefix]
        return _rval

    @staticmethod
    def from_input(obj) -> 'IpLoadBalancing | None':
        if obj:
            _prefix = []
            if obj.get(Y_PREFIX) is not None:
                for x in obj.get(Y_PREFIX):
                    _prefix.append(ResilientHashPrefix.from_input(x))
            return IpLoadBalancing(
                prefix=_prefix,
            )
        return None  # pragma: no cover


class OSPFAreaInfo:
    def __init__(
        self,
        id: str,
        interfaces: list[str] | None = None,
    ):
        self.id = id
        self.interfaces = interfaces

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.id is not None:
            _rval[Y_ID] = self.id
        if self.interfaces is not None:
            _rval[Y_INTERFACES] = self.interfaces
        return _rval

    @staticmethod
    def from_input(obj) -> 'OSPFAreaInfo | None':
        if obj:
            _id = obj.get(Y_ID)
            _interfaces = obj.get(Y_INTERFACES)
            return OSPFAreaInfo(
                id=_id,
                interfaces=_interfaces,
            )
        return None  # pragma: no cover


class OSPFInstanceInfo:
    def __init__(
        self,
        name: str,
        version: str | None = None,
        areas: list[OSPFAreaInfo] | None = None,
    ):
        self.name = name
        self.version = version
        self.areas = areas

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.name is not None:
            _rval[Y_NAME] = self.name
        if self.version is not None:
            _rval[Y_VERSION] = self.version
        if self.areas is not None:
            _rval[Y_AREAS] = [x.to_input() for x in self.areas]
        return _rval

    @staticmethod
    def from_input(obj) -> 'OSPFInstanceInfo | None':
        if obj:
            _name = obj.get(Y_NAME)
            _version = obj.get(Y_VERSION)
            _areas = []
            if obj.get(Y_AREAS) is not None:
                for x in obj.get(Y_AREAS):
                    _areas.append(OSPFAreaInfo.from_input(x))
            return OSPFInstanceInfo(
                name=_name,
                version=_version,
                areas=_areas,
            )
        return None  # pragma: no cover


class OperState:
    def __init__(
        self,
        name: str,
        operationalState: str | None = None,
    ):
        self.name = name
        self.operationalState = operationalState

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.name is not None:
            _rval[Y_NAME] = self.name
        if self.operationalState is not None:
            _rval[Y_OPERATIONALSTATE] = self.operationalState
        return _rval

    @staticmethod
    def from_input(obj) -> 'OperState | None':
        if obj:
            _name = obj.get(Y_NAME)
            _operationalState = obj.get(Y_OPERATIONALSTATE)
            return OperState(
                name=_name,
                operationalState=_operationalState,
            )
        return None  # pragma: no cover


class RouteLeaking:
    def __init__(
        self,
        importPolicy: str,
        exportPolicy: str,
    ):
        self.importPolicy = importPolicy
        self.exportPolicy = exportPolicy

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.importPolicy is not None:
            _rval[Y_IMPORTPOLICY] = self.importPolicy
        if self.exportPolicy is not None:
            _rval[Y_EXPORTPOLICY] = self.exportPolicy
        return _rval

    @staticmethod
    def from_input(obj) -> 'RouteLeaking | None':
        if obj:
            _importPolicy = obj.get(Y_IMPORTPOLICY)
            _exportPolicy = obj.get(Y_EXPORTPOLICY)
            return RouteLeaking(
                importPolicy=_importPolicy,
                exportPolicy=_exportPolicy,
            )
        return None  # pragma: no cover


class RouterSpec:
    def __init__(
        self,
        configuredName: str | None = None,
        type: str | None = None,
        description: str | None = None,
        routerID: str | None = None,
        vni: int | None = None,
        vniPool: str | None = None,
        evi: int | None = None,
        eviPool: str | None = None,
        importTarget: str | None = None,
        exportTarget: str | None = None,
        tunnelIndexPool: str | None = None,
        bgp: BGP | None = None,
        routeLeaking: RouteLeaking | None = None,
        ipLoadBalancing: IpLoadBalancing | None = None,
        nodeSelector: list[str] | None = None,
        ecmp: int | None = None,
    ):
        self.configuredName = configuredName
        self.type = type
        self.description = description
        self.routerID = routerID
        self.vni = vni
        self.vniPool = vniPool
        self.evi = evi
        self.eviPool = eviPool
        self.importTarget = importTarget
        self.exportTarget = exportTarget
        self.tunnelIndexPool = tunnelIndexPool
        self.bgp = bgp
        self.routeLeaking = routeLeaking
        self.ipLoadBalancing = ipLoadBalancing
        self.nodeSelector = nodeSelector
        self.ecmp = ecmp

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.configuredName is not None:
            _rval[Y_CONFIGUREDNAME] = self.configuredName
        if self.type is not None:
            _rval[Y_TYPE] = self.type
        if self.description is not None:
            _rval[Y_DESCRIPTION] = self.description
        if self.routerID is not None:
            _rval[Y_ROUTERID] = self.routerID
        if self.vni is not None:
            _rval[Y_VNI] = self.vni
        if self.vniPool is not None:
            _rval[Y_VNIPOOL] = self.vniPool
        if self.evi is not None:
            _rval[Y_EVI] = self.evi
        if self.eviPool is not None:
            _rval[Y_EVIPOOL] = self.eviPool
        if self.importTarget is not None:
            _rval[Y_IMPORTTARGET] = self.importTarget
        if self.exportTarget is not None:
            _rval[Y_EXPORTTARGET] = self.exportTarget
        if self.tunnelIndexPool is not None:
            _rval[Y_TUNNELINDEXPOOL] = self.tunnelIndexPool
        if self.bgp is not None:
            _rval[Y_BGP] = self.bgp.to_input()
        if self.routeLeaking is not None:
            _rval[Y_ROUTELEAKING] = self.routeLeaking.to_input()
        if self.ipLoadBalancing is not None:
            _rval[Y_IPLOADBALANCING] = self.ipLoadBalancing.to_input()
        if self.nodeSelector is not None:
            _rval[Y_NODESELECTOR] = self.nodeSelector
        if self.ecmp is not None:
            _rval[Y_ECMP] = self.ecmp
        return _rval

    @staticmethod
    def from_input(obj) -> 'RouterSpec | None':
        if obj:
            _configuredName = obj.get(Y_CONFIGUREDNAME)
            _type = obj.get(Y_TYPE, "EVPNVXLAN")
            _description = obj.get(Y_DESCRIPTION)
            _routerID = obj.get(Y_ROUTERID)
            _vni = obj.get(Y_VNI)
            _vniPool = obj.get(Y_VNIPOOL, "vni-pool")
            _evi = obj.get(Y_EVI)
            _eviPool = obj.get(Y_EVIPOOL, "evi-pool")
            _importTarget = obj.get(Y_IMPORTTARGET)
            _exportTarget = obj.get(Y_EXPORTTARGET)
            _tunnelIndexPool = obj.get(Y_TUNNELINDEXPOOL, "tunnel-index-pool")
            _bgp = BGP.from_input(obj.get(Y_BGP))
            _routeLeaking = RouteLeaking.from_input(obj.get(Y_ROUTELEAKING))
            _ipLoadBalancing = IpLoadBalancing.from_input(obj.get(Y_IPLOADBALANCING))
            _nodeSelector = obj.get(Y_NODESELECTOR)
            _ecmp = obj.get(Y_ECMP)
            return RouterSpec(
                configuredName=_configuredName,
                type=_type,
                description=_description,
                routerID=_routerID,
                vni=_vni,
                vniPool=_vniPool,
                evi=_evi,
                eviPool=_eviPool,
                importTarget=_importTarget,
                exportTarget=_exportTarget,
                tunnelIndexPool=_tunnelIndexPool,
                bgp=_bgp,
                routeLeaking=_routeLeaking,
                ipLoadBalancing=_ipLoadBalancing,
                nodeSelector=_nodeSelector,
                ecmp=_ecmp,
            )
        return None  # pragma: no cover


class RouterStatus:
    def __init__(
        self,
        health: int | None = None,
        healthScoreReason: str | None = None,
        operationalState: str | None = None,
        lastChange: str | None = None,
        vni: int | None = None,
        evi: int | None = None,
        tunnelIndex: int | None = None,
        importTarget: str | None = None,
        exportTarget: str | None = None,
        numNodes: int | None = None,
        nodes: list[str] | None = None,
        routedInterfaces: list[str] | None = None,
        irbInterfaces: list[str] | None = None,
        bgpPeers: list[str] | None = None,
        ospfInstances: list[OSPFInstanceInfo] | None = None,
    ):
        self.health = health
        self.healthScoreReason = healthScoreReason
        self.operationalState = operationalState
        self.lastChange = lastChange
        self.vni = vni
        self.evi = evi
        self.tunnelIndex = tunnelIndex
        self.importTarget = importTarget
        self.exportTarget = exportTarget
        self.numNodes = numNodes
        self.nodes = nodes
        self.routedInterfaces = routedInterfaces
        self.irbInterfaces = irbInterfaces
        self.bgpPeers = bgpPeers
        self.ospfInstances = ospfInstances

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
        if self.vni is not None:
            _rval[Y_VNI] = self.vni
        if self.evi is not None:
            _rval[Y_EVI] = self.evi
        if self.tunnelIndex is not None:
            _rval[Y_TUNNELINDEX] = self.tunnelIndex
        if self.importTarget is not None:
            _rval[Y_IMPORTTARGET] = self.importTarget
        if self.exportTarget is not None:
            _rval[Y_EXPORTTARGET] = self.exportTarget
        if self.numNodes is not None:
            _rval[Y_NUMNODES] = self.numNodes
        if self.nodes is not None:
            _rval[Y_NODES] = self.nodes
        if self.routedInterfaces is not None:
            _rval[Y_ROUTEDINTERFACES] = self.routedInterfaces
        if self.irbInterfaces is not None:
            _rval[Y_IRBINTERFACES] = self.irbInterfaces
        if self.bgpPeers is not None:
            _rval[Y_BGPPEERS] = self.bgpPeers
        if self.ospfInstances is not None:
            _rval[Y_OSPFINSTANCES] = [x.to_input() for x in self.ospfInstances]
        return _rval

    @staticmethod
    def from_input(obj) -> 'RouterStatus | None':
        if obj:
            _health = obj.get(Y_HEALTH)
            _healthScoreReason = obj.get(Y_HEALTHSCOREREASON)
            _operationalState = obj.get(Y_OPERATIONALSTATE)
            _lastChange = obj.get(Y_LASTCHANGE)
            _vni = obj.get(Y_VNI)
            _evi = obj.get(Y_EVI)
            _tunnelIndex = obj.get(Y_TUNNELINDEX)
            _importTarget = obj.get(Y_IMPORTTARGET)
            _exportTarget = obj.get(Y_EXPORTTARGET)
            _numNodes = obj.get(Y_NUMNODES)
            _nodes = obj.get(Y_NODES)
            _routedInterfaces = obj.get(Y_ROUTEDINTERFACES)
            _irbInterfaces = obj.get(Y_IRBINTERFACES)
            _bgpPeers = obj.get(Y_BGPPEERS)
            _ospfInstances = []
            if obj.get(Y_OSPFINSTANCES) is not None:
                for x in obj.get(Y_OSPFINSTANCES):
                    _ospfInstances.append(OSPFInstanceInfo.from_input(x))
            return RouterStatus(
                health=_health,
                healthScoreReason=_healthScoreReason,
                operationalState=_operationalState,
                lastChange=_lastChange,
                vni=_vni,
                evi=_evi,
                tunnelIndex=_tunnelIndex,
                importTarget=_importTarget,
                exportTarget=_exportTarget,
                numNodes=_numNodes,
                nodes=_nodes,
                routedInterfaces=_routedInterfaces,
                irbInterfaces=_irbInterfaces,
                bgpPeers=_bgpPeers,
                ospfInstances=_ospfInstances,
            )
        return None  # pragma: no cover


class Router:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: RouterSpec | None = None,
        status: RouterStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = ROUTER_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'Router | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = RouterSpec.from_input(obj.get(Y_SPEC, None))
            _status = RouterStatus.from_input(obj.get(Y_STATUS))
            return Router(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class RouterList:
    def __init__(
        self,
        items: list[Router],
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
    def from_input(obj) -> 'RouterList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return RouterList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover
