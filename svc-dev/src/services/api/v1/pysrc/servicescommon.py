#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
Y_FILTERS = 'filters'
Y_QOSPOLICY = 'qosPolicy'
Y_ENABLED = 'enabled'
Y_CURRENTHOPLIMIT = 'currentHopLimit'
Y_IPMTU = 'ipMTU'
Y_MANAGEDCONFIGURATIONFLAG = 'managedConfigurationFlag'
Y_OTHERCONFIGURATIONFLAG = 'otherConfigurationFlag'
Y_MAXADVERTISEMENTINTERVAL = 'maxAdvertisementInterval'
Y_MINADVERTISEMENTINTERVAL = 'minAdvertisementInterval'
Y_REACHABLETIME = 'reachableTime'
Y_RETRANSMITTIME = 'retransmitTime'
Y_ROUTERLIFETIME = 'routerLifetime'
Y_PREFIXES = 'prefixes'
Y_PREFIX = 'prefix'
Y_AUTONOMOUSFLAG = 'autonomousFlag'
Y_ONLINKFLAG = 'onLinkFlag'
Y_PREFERREDLIFETIME = 'preferredLifetime'
Y_VALIDLIFETIME = 'validLifetime'
Y_DIRECTEDBROADCAST = 'directedBroadcast'
Y_DYNAMIC = 'dynamic'
Y_EVPN = 'evpn'
Y_STATIC = 'static'
Y_POPULATE = 'populate'
Y_DATAPATHPROGRAMMING = 'datapathProgramming'


class Egress:
    def __init__(
        self,
        filters: list[str] | None = None,
        qosPolicy: list[str] | None = None,
    ):
        self.filters = filters
        self.qosPolicy = qosPolicy

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.filters is not None:
            _rval[Y_FILTERS] = self.filters
        if self.qosPolicy is not None:
            _rval[Y_QOSPOLICY] = self.qosPolicy
        return _rval

    @staticmethod
    def from_input(obj) -> 'Egress | None':
        if obj:
            _filters = obj.get(Y_FILTERS)
            _qosPolicy = obj.get(Y_QOSPOLICY)
            return Egress(
                filters=_filters,
                qosPolicy=_qosPolicy,
            )
        return None  # pragma: no cover


class HostRouteTypePopulate:
    def __init__(
        self,
        populate: bool | None = None,
        datapathProgramming: bool | None = None,
    ):
        self.populate = populate
        self.datapathProgramming = datapathProgramming

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.populate is not None:
            _rval[Y_POPULATE] = self.populate
        if self.datapathProgramming is not None:
            _rval[Y_DATAPATHPROGRAMMING] = self.datapathProgramming
        return _rval

    @staticmethod
    def from_input(obj) -> 'HostRouteTypePopulate | None':
        if obj:
            _populate = obj.get(Y_POPULATE, False)
            _datapathProgramming = obj.get(Y_DATAPATHPROGRAMMING)
            return HostRouteTypePopulate(
                populate=_populate,
                datapathProgramming=_datapathProgramming,
            )
        return None  # pragma: no cover


class HostRoutes:
    def __init__(
        self,
        dynamic: HostRouteTypePopulate | None = None,
        evpn: HostRouteTypePopulate | None = None,
        static: HostRouteTypePopulate | None = None,
    ):
        self.dynamic = dynamic
        self.evpn = evpn
        self.static = static

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.dynamic is not None:
            _rval[Y_DYNAMIC] = self.dynamic.to_input()
        if self.evpn is not None:
            _rval[Y_EVPN] = self.evpn.to_input()
        if self.static is not None:
            _rval[Y_STATIC] = self.static.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'HostRoutes | None':
        if obj:
            _dynamic = HostRouteTypePopulate.from_input(obj.get(Y_DYNAMIC))
            _evpn = HostRouteTypePopulate.from_input(obj.get(Y_EVPN))
            _static = HostRouteTypePopulate.from_input(obj.get(Y_STATIC))
            return HostRoutes(
                dynamic=_dynamic,
                evpn=_evpn,
                static=_static,
            )
        return None  # pragma: no cover


class IPv4Parameters:
    def __init__(
        self,
        directedBroadcast: bool | None = None,
    ):
        self.directedBroadcast = directedBroadcast

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.directedBroadcast is not None:
            _rval[Y_DIRECTEDBROADCAST] = self.directedBroadcast
        return _rval

    @staticmethod
    def from_input(obj) -> 'IPv4Parameters | None':
        if obj:
            _directedBroadcast = obj.get(Y_DIRECTEDBROADCAST)
            return IPv4Parameters(
                directedBroadcast=_directedBroadcast,
            )
        return None  # pragma: no cover


class IPv6Prefix:
    def __init__(
        self,
        prefix: str,
        autonomousFlag: bool | None = None,
        onLinkFlag: bool | None = None,
        preferredLifetime: int | None = None,
        validLifetime: int | None = None,
    ):
        self.prefix = prefix
        self.autonomousFlag = autonomousFlag
        self.onLinkFlag = onLinkFlag
        self.preferredLifetime = preferredLifetime
        self.validLifetime = validLifetime

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.prefix is not None:
            _rval[Y_PREFIX] = self.prefix
        if self.autonomousFlag is not None:
            _rval[Y_AUTONOMOUSFLAG] = self.autonomousFlag
        if self.onLinkFlag is not None:
            _rval[Y_ONLINKFLAG] = self.onLinkFlag
        if self.preferredLifetime is not None:
            _rval[Y_PREFERREDLIFETIME] = self.preferredLifetime
        if self.validLifetime is not None:
            _rval[Y_VALIDLIFETIME] = self.validLifetime
        return _rval

    @staticmethod
    def from_input(obj) -> 'IPv6Prefix | None':
        if obj:
            _prefix = obj.get(Y_PREFIX)
            _autonomousFlag = obj.get(Y_AUTONOMOUSFLAG, True)
            _onLinkFlag = obj.get(Y_ONLINKFLAG, True)
            _preferredLifetime = obj.get(Y_PREFERREDLIFETIME, 604800)
            _validLifetime = obj.get(Y_VALIDLIFETIME, 2592000)
            return IPv6Prefix(
                prefix=_prefix,
                autonomousFlag=_autonomousFlag,
                onLinkFlag=_onLinkFlag,
                preferredLifetime=_preferredLifetime,
                validLifetime=_validLifetime,
            )
        return None  # pragma: no cover


class IPv6RouterAdvertisement:
    def __init__(
        self,
        enabled: bool,
        currentHopLimit: int,
        managedConfigurationFlag: bool,
        otherConfigurationFlag: bool,
        maxAdvertisementInterval: int,
        minAdvertisementInterval: int,
        retransmitTime: int,
        routerLifetime: int,
        ipMTU: int | None = None,
        reachableTime: int | None = None,
        prefixes: list[IPv6Prefix] | None = None,
    ):
        self.enabled = enabled
        self.currentHopLimit = currentHopLimit
        self.managedConfigurationFlag = managedConfigurationFlag
        self.otherConfigurationFlag = otherConfigurationFlag
        self.maxAdvertisementInterval = maxAdvertisementInterval
        self.minAdvertisementInterval = minAdvertisementInterval
        self.retransmitTime = retransmitTime
        self.routerLifetime = routerLifetime
        self.ipMTU = ipMTU
        self.reachableTime = reachableTime
        self.prefixes = prefixes

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.enabled is not None:
            _rval[Y_ENABLED] = self.enabled
        if self.currentHopLimit is not None:
            _rval[Y_CURRENTHOPLIMIT] = self.currentHopLimit
        if self.managedConfigurationFlag is not None:
            _rval[Y_MANAGEDCONFIGURATIONFLAG] = self.managedConfigurationFlag
        if self.otherConfigurationFlag is not None:
            _rval[Y_OTHERCONFIGURATIONFLAG] = self.otherConfigurationFlag
        if self.maxAdvertisementInterval is not None:
            _rval[Y_MAXADVERTISEMENTINTERVAL] = self.maxAdvertisementInterval
        if self.minAdvertisementInterval is not None:
            _rval[Y_MINADVERTISEMENTINTERVAL] = self.minAdvertisementInterval
        if self.retransmitTime is not None:
            _rval[Y_RETRANSMITTIME] = self.retransmitTime
        if self.routerLifetime is not None:
            _rval[Y_ROUTERLIFETIME] = self.routerLifetime
        if self.ipMTU is not None:
            _rval[Y_IPMTU] = self.ipMTU
        if self.reachableTime is not None:
            _rval[Y_REACHABLETIME] = self.reachableTime
        if self.prefixes is not None:
            _rval[Y_PREFIXES] = [x.to_input() for x in self.prefixes]
        return _rval

    @staticmethod
    def from_input(obj) -> 'IPv6RouterAdvertisement | None':
        if obj:
            _enabled = obj.get(Y_ENABLED, False)
            _currentHopLimit = obj.get(Y_CURRENTHOPLIMIT, 64)
            _managedConfigurationFlag = obj.get(Y_MANAGEDCONFIGURATIONFLAG, False)
            _otherConfigurationFlag = obj.get(Y_OTHERCONFIGURATIONFLAG, False)
            _maxAdvertisementInterval = obj.get(Y_MAXADVERTISEMENTINTERVAL, 600)
            _minAdvertisementInterval = obj.get(Y_MINADVERTISEMENTINTERVAL, 200)
            _retransmitTime = obj.get(Y_RETRANSMITTIME, 0)
            _routerLifetime = obj.get(Y_ROUTERLIFETIME, 1800)
            _ipMTU = obj.get(Y_IPMTU)
            _reachableTime = obj.get(Y_REACHABLETIME, 0)
            _prefixes = []
            if obj.get(Y_PREFIXES) is not None:
                for x in obj.get(Y_PREFIXES):
                    _prefixes.append(IPv6Prefix.from_input(x))
            return IPv6RouterAdvertisement(
                enabled=_enabled,
                currentHopLimit=_currentHopLimit,
                managedConfigurationFlag=_managedConfigurationFlag,
                otherConfigurationFlag=_otherConfigurationFlag,
                maxAdvertisementInterval=_maxAdvertisementInterval,
                minAdvertisementInterval=_minAdvertisementInterval,
                retransmitTime=_retransmitTime,
                routerLifetime=_routerLifetime,
                ipMTU=_ipMTU,
                reachableTime=_reachableTime,
                prefixes=_prefixes,
            )
        return None  # pragma: no cover


class Ingress:
    def __init__(
        self,
        filters: list[str] | None = None,
        qosPolicy: list[str] | None = None,
    ):
        self.filters = filters
        self.qosPolicy = qosPolicy

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.filters is not None:
            _rval[Y_FILTERS] = self.filters
        if self.qosPolicy is not None:
            _rval[Y_QOSPOLICY] = self.qosPolicy
        return _rval

    @staticmethod
    def from_input(obj) -> 'Ingress | None':
        if obj:
            _filters = obj.get(Y_FILTERS)
            _qosPolicy = obj.get(Y_QOSPOLICY)
            return Ingress(
                filters=_filters,
                qosPolicy=_qosPolicy,
            )
        return None  # pragma: no cover
