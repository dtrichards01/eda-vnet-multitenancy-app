#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
Y_CONFIGS = 'configs'
Y_PATH = 'path'
Y_CONFIG = 'config'
# Package objects (GVK Schemas)
STATECONFIG_SCHEMA = eda.Schema(group='services.eda.nokia.com', version='v1alpha1', kind='StateConfig')


class StateConfigTuple:
    def __init__(
        self,
        path: str,
        config: str | None = None,
    ):
        self.path = path
        self.config = config

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.path is not None:
            _rval[Y_PATH] = self.path
        if self.config is not None:
            _rval[Y_CONFIG] = self.config
        return _rval

    @staticmethod
    def from_input(obj) -> 'StateConfigTuple | None':
        if obj:
            _path = obj.get(Y_PATH)
            _config = obj.get(Y_CONFIG)
            return StateConfigTuple(
                path=_path,
                config=_config,
            )
        return None  # pragma: no cover


class StateConfigSpec:
    def __init__(
        self,
        configs: list[StateConfigTuple],
    ):
        self.configs = configs

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.configs is not None:
            _rval[Y_CONFIGS] = [x.to_input() for x in self.configs]
        return _rval

    @staticmethod
    def from_input(obj) -> 'StateConfigSpec | None':
        if obj:
            _configs = []
            if obj.get(Y_CONFIGS) is not None:
                for x in obj.get(Y_CONFIGS):
                    _configs.append(StateConfigTuple.from_input(x))
            return StateConfigSpec(
                configs=_configs,
            )
        return None  # pragma: no cover


class StateConfigStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'StateConfigStatus | None':
        if obj:
            return StateConfigStatus(
            )
        return None  # pragma: no cover


class StateConfig:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: StateConfigSpec | None = None,
        status: StateConfigStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = STATECONFIG_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'StateConfig | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = StateConfigSpec.from_input(obj.get(Y_SPEC, None))
            _status = StateConfigStatus.from_input(obj.get(Y_STATUS))
            return StateConfig(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class StateConfigList:
    def __init__(
        self,
        items: list[StateConfig],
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
    def from_input(obj) -> 'StateConfigList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return StateConfigList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover
