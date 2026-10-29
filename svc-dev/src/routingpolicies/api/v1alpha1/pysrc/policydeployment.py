#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
Y_NODE = 'node'
Y_POLICY = 'policy'
# Package objects (GVK Schemas)
POLICYDEPLOYMENT_SCHEMA = eda.Schema(group='routingpolicies.eda.nokia.com', version='v1alpha1', kind='PolicyDeployment')


class PolicyDeploymentSpec:
    def __init__(
        self,
        node: str,
        policy: str | None = None,
    ):
        self.node = node
        self.policy = policy

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.node is not None:
            _rval[Y_NODE] = self.node
        if self.policy is not None:
            _rval[Y_POLICY] = self.policy
        return _rval

    @staticmethod
    def from_input(obj) -> 'PolicyDeploymentSpec | None':
        if obj:
            _node = obj.get(Y_NODE)
            _policy = obj.get(Y_POLICY)
            return PolicyDeploymentSpec(
                node=_node,
                policy=_policy,
            )
        return None  # pragma: no cover


class PolicyDeploymentStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'PolicyDeploymentStatus | None':
        if obj:
            return PolicyDeploymentStatus(
            )
        return None  # pragma: no cover


class PolicyDeployment:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: PolicyDeploymentSpec | None = None,
        status: PolicyDeploymentStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = POLICYDEPLOYMENT_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'PolicyDeployment | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = PolicyDeploymentSpec.from_input(obj.get(Y_SPEC, None))
            _status = PolicyDeploymentStatus.from_input(obj.get(Y_STATUS))
            return PolicyDeployment(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class PolicyDeploymentList:
    def __init__(
        self,
        items: list[PolicyDeployment],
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
    def from_input(obj) -> 'PolicyDeploymentList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return PolicyDeploymentList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover
