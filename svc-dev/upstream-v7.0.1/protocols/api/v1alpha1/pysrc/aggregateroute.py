#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
Y_PREFIXES = 'prefixes'
Y_ROUTER = 'router'
Y_NODES = 'nodes'
Y_GENERATEICMP = 'generateICMP'
Y_SUMMARYONLY = 'summaryOnly'
Y_AGGREGATORIP = 'aggregatorIP'
Y_AGGREGATORASN = 'aggregatorASN'
# Package objects (GVK Schemas)
AGGREGATEROUTE_SCHEMA = eda.Schema(group='protocols.eda.nokia.com', version='v1alpha1', kind='AggregateRoute')


class AggregateRouteSpec:
    def __init__(
        self,
        prefixes: list[str],
        router: str,
        nodes: list[str] | None = None,
        generateICMP: bool | None = None,
        summaryOnly: bool | None = None,
        aggregatorIP: str | None = None,
        aggregatorASN: int | None = None,
    ):
        self.prefixes = prefixes
        self.router = router
        self.nodes = nodes
        self.generateICMP = generateICMP
        self.summaryOnly = summaryOnly
        self.aggregatorIP = aggregatorIP
        self.aggregatorASN = aggregatorASN

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.prefixes is not None:
            _rval[Y_PREFIXES] = self.prefixes
        if self.router is not None:
            _rval[Y_ROUTER] = self.router
        if self.nodes is not None:
            _rval[Y_NODES] = self.nodes
        if self.generateICMP is not None:
            _rval[Y_GENERATEICMP] = self.generateICMP
        if self.summaryOnly is not None:
            _rval[Y_SUMMARYONLY] = self.summaryOnly
        if self.aggregatorIP is not None:
            _rval[Y_AGGREGATORIP] = self.aggregatorIP
        if self.aggregatorASN is not None:
            _rval[Y_AGGREGATORASN] = self.aggregatorASN
        return _rval

    @staticmethod
    def from_input(obj) -> 'AggregateRouteSpec | None':
        if obj:
            _prefixes = obj.get(Y_PREFIXES)
            _router = obj.get(Y_ROUTER)
            _nodes = obj.get(Y_NODES)
            _generateICMP = obj.get(Y_GENERATEICMP)
            _summaryOnly = obj.get(Y_SUMMARYONLY)
            _aggregatorIP = obj.get(Y_AGGREGATORIP)
            _aggregatorASN = obj.get(Y_AGGREGATORASN)
            return AggregateRouteSpec(
                prefixes=_prefixes,
                router=_router,
                nodes=_nodes,
                generateICMP=_generateICMP,
                summaryOnly=_summaryOnly,
                aggregatorIP=_aggregatorIP,
                aggregatorASN=_aggregatorASN,
            )
        return None  # pragma: no cover


class AggregateRouteStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'AggregateRouteStatus | None':
        if obj:
            return AggregateRouteStatus(
            )
        return None  # pragma: no cover


class AggregateRoute:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: AggregateRouteSpec | None = None,
        status: AggregateRouteStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = AGGREGATEROUTE_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'AggregateRoute | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = AggregateRouteSpec.from_input(obj.get(Y_SPEC, None))
            _status = AggregateRouteStatus.from_input(obj.get(Y_STATUS))
            return AggregateRoute(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class AggregateRouteList:
    def __init__(
        self,
        items: list[AggregateRoute],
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
    def from_input(obj) -> 'AggregateRouteList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return AggregateRouteList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover
