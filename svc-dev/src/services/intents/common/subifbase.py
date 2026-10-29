import eda_config as ecfg
import eda_common as eda
from utils.timestamp import get_normalized_timestamp, get_timestamp_from_nanoseconds
from utils.state import get_state_params
import json
import utils.exceptions as e
from utils.schema import CONFIG_SCHEMA
from utils.log import log_msg
from common.constants import SCOPE_GLOBAL
from common.alarm_constants import SUBINTF_DOWN
from services.intents.common.utils import SrlUtils, SrosUtils, SRL_MAC_DD_ACTION, AlarmUtils, BGP_INSTANCE_ID_1, EdaUtils
from services.intents.common.utils import SUBIF_ANY, SUBIF_DEFAULT, SUBIF_UNTAGGED
from common.constants import PLATFORM_SRL, PLATFORM_SROS, PLATFORM_EOS, PLATFORM_NXOS, TAG_PLATFORM
from services.intents.common.utils import (
    TAG_OPER_DOWN_REASON,
    TAG_JSPATH,
    ENUM_OPER_STATE_UNKNOWN,
    ENUM_OPER_STATE_DOWN,
    ENUM_OPER_STATE_UP,
    TAG_PARENT_ALARMS,
)
from interfaces.intents.common.utils import get_intf_mem_down_alarm_name

from services.intents.common.imports import (
    vlan as api_vlan,
    vlanstate as api_vlanstate,
    Y_METADATA,
    Y_NAME,
    Y_SPEC,
    bridgedomain as api_bridgedomain,
)

# Allocation key prefixes — must match the cr_prefix used in create_subif_configs.
CR_PREFIX_VLAN = 'v'
CR_PREFIX_VLAN_UPLINK = 'vu'
CR_PREFIX_BRIDGE_INTF = 'b'
CR_PREFIX_BRIDGE_INTF_UPLINK = 'bu'


class SrlSubIfBase:
    def create_subif_configs(self,
                             cr_prefix,
                             handle_uplink,
                             input_cr_name,
                             desc,
                             node_cr,
                             intf_infos,
                             bridge_domain,
                             vlan_id,
                             vlan_pool,
                             ingress_ref_map,
                             egress_ref_map,
                             mac_dd_action,
                             l2_mtu,
                             split_hor_grp,
                             interface_index_pool_name,
                             config_ns=None,
                             owner_ns=None):
        node_name = node_cr[Y_METADATA][Y_NAME]
        node_platform = node_cr[Y_SPEC].get(TAG_PLATFORM)
        configs = []
        ret_subif_list = []
        subif_configs = []
        sh_grps = {}
        subif_desc = desc if desc is not None else input_cr_name

        # for each interface, create subinterface config.
        for intf_info in intf_infos:
            subif_cfg = {
                'admin-state': 'enable',
                'type': 'bridged',
                'vlan': {}
            }
            node_if_name = intf_info['nodeInterface']
            norm_if_name = intf_info['interface']
            intf_res_name = intf_info['interfaceResource']

            vlan_id, subif_index = self.set_vlan_config(subif_cfg=subif_cfg,
                                                        vlan_id=vlan_id,
                                                        vlan_pool=vlan_pool,
                                                        alloc_key=f'{cr_prefix}-{input_cr_name}')

            if interface_index_pool_name is not None:
                migr_sub_if_index = SrlUtils.get_subif_index(pool_name=interface_index_pool_name,
                                                             intf_res_name=intf_res_name,
                                                             key=f'{cr_prefix}-{input_cr_name}')
                if migr_sub_if_index is not None:
                    subif_index = migr_sub_if_index

            if handle_uplink is True:
                subif_desc = f'uplink-vlan-{vlan_id}'
            subif_cfg['description'] = subif_desc

            subif_name = SrlUtils.get_subif_name(ifname=node_if_name, subif_index=subif_index)
            self.add_ingress_egress_config(ingress_ref_map=ingress_ref_map,
                                           egress_ref_map=egress_ref_map,
                                           node_if_name=node_if_name,
                                           subif_index=subif_index,
                                           configs=configs,
                                           node_platform=node_platform)
            self.set_macDuplicationDetectionAction_cfg(mac_dd_action=mac_dd_action, subif_cfg=subif_cfg)
            self.set_l2MTU(l2_mtu=l2_mtu, subif_cfg=subif_cfg)
            # update lists
            ref_cfg = {'name': subif_name}
            # refer split horizon group in interface ref
            if split_hor_grp and len(split_hor_grp) > 0:
                ref_cfg['bridge-table'] = {'split-horizon-group': split_hor_grp}
                # to add list of split_horizon group in bridge domain
                if sh_grps.get(split_hor_grp, None) is None:
                    sh_grps[split_hor_grp] = {'name': split_hor_grp}
            subif_configs.append(ref_cfg)
            ret_subif_list.append({api_vlanstate.constants.Y_INTERFACE: norm_if_name,
                                   api_vlanstate.constants.Y_NODEINTERFACE: node_if_name,
                                   api_vlanstate.constants.Y_NODE: node_name,
                                   api_vlanstate.constants.Y_OPERATINGSYSTEM: PLATFORM_SRL,
                                   api_vlanstate.constants.Y_SUBINTERFACEINDEX: subif_index,
                                   api_vlanstate.constants.Y_VLANID: vlan_id,
                                   api_vlanstate.constants.Y_INTERFACERESOURCE: intf_info['interfaceResource']
                                   })
            # add subinterface config to configs.
            path = f'.interface{{.name=="{node_if_name}"}}.subinterface{{.index=={subif_index}}}'
            log_msg(path, dict=subif_cfg)
            configs.append({
                "path": path,
                "config": json.dumps(subif_cfg),
                "operation": "Create"
            })

        # add interfaces to bridge network-instance
        bd_config = {
            'interface': subif_configs,
        }
        if len(sh_grps) > 0:
            bd_config['bridge-table'] = {'split-horizon-group': list(sh_grps.values())}

        path = f'.network-instance{{.name=="{bridge_domain}"}}'
        log_msg(path, dict=bd_config)
        configs.append({
            "path": path,
            "config": json.dumps(bd_config),
            "operation": "Update"
        })

        # create node config cr for vlan.
        EdaUtils.update_node_config(name=f'{cr_prefix}-cfg-{input_cr_name}-{node_name}', node_name=node_name,
                                    configs=configs, config_ns=config_ns, owner_ns=owner_ns)

        # return ret_subif_list for vlanstate CR.
        return ret_subif_list

    def set_vlan_config(self, vlan_id, alloc_key, subif_cfg, vlan_pool=None):
        if vlan_id == 'pool' and vlan_pool is None:
            raise e.InvalidInput('vlanIdPool is required to allocate vlanID from pool')
        if vlan_id == 'pool':
            vlan_pool_obj = ecfg.Pool(
                name=vlan_pool, scope=SCOPE_GLOBAL, type=ecfg.Pool.TYPE_INDEX)
            vlan_id = str(vlan_pool_obj.alloc(alloc_key))
            log_msg(f'Got VLAN allocation for {alloc_key}: {vlan_id}')

        sub_if_id = SUBIF_DEFAULT
        encap_cfg = {}
        is_comma_list = ',' in vlan_id
        vlan_strs = [v.strip() for v in vlan_id.split(',')] if is_comma_list else [vlan_id]
        for vid in vlan_strs:
            if vid == 'any':
                encap_cfg['single-tagged'] = {'vlan-id': 'optional'}
                sub_if_id = SUBIF_ANY
            elif vid == 'untagged':
                encap_cfg['untagged'] = {}
                sub_if_id = SUBIF_UNTAGGED
            elif '-' in vid or (is_comma_list and vid.isdigit()):
                # A bare digit inside a comma list is treated as a single-VLAN range (start==end),
                # consistent with "50,100-110,20" being equivalent to "50-50,100-110,20-20".
                if '-' in vid:
                    lo, hi = vid.split('-')
                else:
                    lo = hi = vid
                single_tagged_range = encap_cfg.setdefault('single-tagged-range', {})
                ranges = single_tagged_range.setdefault('low-vlan-id', [])
                ranges.append({'range-low-vlan-id': lo, 'high-vlan-id': hi})
                if sub_if_id == SUBIF_DEFAULT:
                    sub_if_id = int(lo)
            elif vid.isdigit():
                encap_cfg['single-tagged'] = {'vlan-id': vid}
                sub_if_id = int(vid)
        subif_cfg['vlan']['encap'] = encap_cfg
        return vlan_id, sub_if_id

    def add_ingress_egress_config(self, ingress_ref_map, egress_ref_map, node_if_name, subif_index, configs, node_platform):
        pass

    def set_macDuplicationDetectionAction_cfg(self, mac_dd_action, subif_cfg):
        if mac_dd_action:
            subif_cfg.setdefault(
                'bridge-table', {'mac-duplication': {'action': SRL_MAC_DD_ACTION[mac_dd_action]}})

    def set_l2MTU(self, l2_mtu, subif_cfg):
        if l2_mtu is not None:
            subif_cfg['l2-mtu'] = l2_mtu


class SrosSubIfBase:
    def create_subif_configs(self,
                             cr_prefix,
                             handle_uplink,
                             input_cr_name,
                             desc,
                             node_cr,
                             intf_infos,
                             bridge_domain,
                             vlan_id,
                             vlan_pool,
                             ingress_ref_map,
                             egress_ref_map,
                             mac_dd_action,
                             l2_mtu,
                             split_hor_grp,
                             bridge_domain_type=None,
                             config_ns=None,
                             owner_ns=None):

        node_name = node_cr[Y_METADATA][Y_NAME]
        configs = []
        ret_subif_list = []
        subif_configs = []
        sh_grps = {}
        include_mh_mode_cfg = False
        subif_desc = desc if desc is not None else input_cr_name
        # for each interface, create subinterface config.
        for intf_info in intf_infos:
            subif_cfg = {
                'admin-state': 'enable',
            }
            if split_hor_grp and len(split_hor_grp) > 0:
                subif_cfg['split-horizon-group'] = split_hor_grp
                # to add list of split_horizon group in bridge domain
                if sh_grps.get(split_hor_grp, None) is None:
                    sh_grps[split_hor_grp] = {'shg-name': split_hor_grp}

            node_if_name = intf_info['nodeInterface']
            norm_if_name = intf_info['interface']

            state_vlan_id, cp_config_entry, cp_id = self.set_vlan_config(
                subif_cfg=subif_cfg,
                vlan_id=vlan_id,
                vlan_pool=vlan_pool,
                alloc_key=f'{cr_prefix}-{input_cr_name}',
                intf_name=node_if_name,
                node_name=node_name,
            )
            if cp_config_entry is not None:
                configs.append(cp_config_entry)
            # For VLAN-pool allocation the actual numeric ID must propagate to subsequent
            # interfaces in the loop.  For connection-profile (range) cases, keep the
            # original range string so the next iteration's pool lookup still works.
            if vlan_id == 'pool':
                vlan_id = state_vlan_id

            if handle_uplink is True:
                subif_desc = f'uplink-vlan-{vlan_id}'
            subif_cfg['description'] = subif_desc

            self.add_ingress_egress_config(ingress_ref_map=ingress_ref_map,
                                           egress_ref_map=egress_ref_map,
                                           configs=configs,
                                           bridge_domain=bridge_domain,
                                           sap_id=subif_cfg['sap-id'])

            subif_configs.append(subif_cfg)
            subif_entry = {api_vlanstate.constants.Y_INTERFACE: norm_if_name,
                           api_vlanstate.constants.Y_NODEINTERFACE: node_if_name,
                           api_vlanstate.constants.Y_NODE: node_name,
                           api_vlanstate.constants.Y_OPERATINGSYSTEM: PLATFORM_SROS,
                           api_vlanstate.constants.Y_VLANID: vlan_id,
                           api_vlanstate.constants.Y_INTERFACERESOURCE: intf_info['interfaceResource']}
            if cp_id is not None:
                subif_entry[api_vlanstate.constants.Y_SUBINTERFACEINDEX] = cp_id
            ret_subif_list.append(subif_entry)
            if intf_info.get('isMHLag', False) is True:
                include_mh_mode_cfg = True

        # add interfaces to bridge network-instance
        bd_config = {
            'sap': subif_configs,
        }
        if len(sh_grps) > 0:
            bd_config['split-horizon-group'] = list(sh_grps.values())

        path = f'.configure.service.vpls{{.service-name=="{bridge_domain}"}}'
        log_msg(path, dict=bd_config)
        configs.append({
            "path": path,
            "config": json.dumps(bd_config),
            "operation": "Update"
        })

        # create node config cr for vlan.
        EdaUtils.update_node_config(name=f'{cr_prefix}-cfg-{input_cr_name}-{node_name}', node_name=node_name,
                                    configs=configs, config_ns=config_ns, owner_ns=owner_ns)
        if include_mh_mode_cfg is True:
            if bridge_domain_type == api_bridgedomain.ENUM_BRIDGEDOMAINSPEC_TYPE_EVPNMPLS:
                mh_mode_cfg = {'mh-mode': 'network'}
                path = (
                    f'.configure.service.vpls{{.service-name=="{bridge_domain}"}}'
                    f'.bgp-evpn.mpls{{.bgp-instance=={BGP_INSTANCE_ID_1}}}')
            else:
                mh_mode_cfg = {
                    'mh-mode': 'network',
                    'routes': {'auto-disc': {'advertise': True}}
                }
                path = (
                    f'.configure.service.vpls{{.service-name=="{bridge_domain}"}}'
                    f'.bgp-evpn.vxlan{{.bgp-instance=={BGP_INSTANCE_ID_1}}}')

            EdaUtils.update_node_config(name=f'{cr_prefix}-cfg-{input_cr_name}-{node_name}-mh', node_name=node_name,
                                        configs=[{'path': path, 'config': json.dumps(mh_mode_cfg), 'operation': 'Update'}],
                                        config_ns=config_ns, owner_ns=owner_ns)

        return ret_subif_list

    def set_vlan_config(self, vlan_id, alloc_key, subif_cfg, intf_name, node_name, vlan_pool=None):
        if vlan_id == 'pool' and vlan_pool is None:
            raise e.InvalidInput('vlanIdPool is required to allocate vlanID from pool')
        if vlan_id == 'pool':
            vlan_pool_obj = ecfg.Pool(
                name=vlan_pool, scope=SCOPE_GLOBAL, type=ecfg.Pool.TYPE_INDEX)
            vlan_id = str(vlan_pool_obj.alloc(alloc_key))
            log_msg(f'Got VLAN allocation for {alloc_key}: {vlan_id}')

        cp_config_entry, cp_id = SrosUtils.set_sap_id(vlan_id, intf_name, node_name, alloc_key, subif_cfg)
        return vlan_id, cp_config_entry, cp_id

    def add_ingress_egress_config(self, ingress_ref_map, egress_ref_map, bridge_domain, sap_id, configs):
        path = f'.configure.service.vpls{{.service-name=="{bridge_domain}"}}.sap{{.sap-id=="{sap_id}"}}'
        SrosUtils.add_ingress_egress_config(configs=configs,
                                            path=path,
                                            ingress_ref_map=ingress_ref_map,
                                            egress_ref_map=egress_ref_map)


class SrlSubIfStateBase:
    ENUM_NETINS_INTF_OPER_STATE_UP = 'up'

    def handle_cr(self, schema, resource_name: str, bridgeDomain: str, subif_obj: api_vlanstate.Subinterface, ns=None):
        sub_if_state_obj = subif_obj.to_input()
        sub_if_extra_params = {}
        sub_if_path = f'.node{{.name=="{subif_obj.node}"}}.{subif_obj.operating_system}.interface{{.name=="{subif_obj.node_interface}"}}.subinterface{{.index=={subif_obj.subinterface_index}}}'
        sub_if_state = get_state_params(sub_if_path, ['admin-state', 'oper-state', 'oper-down-reason'], False, ns=ns)
        sub_if_alarm_name = None
        if sub_if_state is not None:  # pragma: no cover
            sub_if_state_obj[api_vlan.constants.Y_ENABLED] = False if sub_if_state.get('admin-state', 'disable') == 'disable' else True
            if sub_if_state.get('oper-state', ENUM_OPER_STATE_DOWN) == ENUM_OPER_STATE_DOWN:
                intf_member_down_alarm_name = get_intf_mem_down_alarm_name(node_name=subif_obj.node, intf_resource=subif_obj.interface_resource, intf_member_name=subif_obj.interface)
                sub_if_alarm_name = f'{SUBINTF_DOWN}-{subif_obj.node}-{subif_obj.interface}-vlan-{subif_obj.vlan_id}'
                AlarmUtils.raise_subinterfacedown_alarm(schema=schema,
                                                        resource_name=resource_name,
                                                        alarm_name=sub_if_alarm_name,
                                                        node_name=subif_obj.node,
                                                        jspath=sub_if_path,
                                                        oper_down_reason=sub_if_state.get('oper-down-reason', ''),
                                                        parent_alarms=[intf_member_down_alarm_name] if intf_member_down_alarm_name is not None else [])

        bridge_if_down_parent_alarms = []
        nw_inst_intf_name = subif_obj.node_interface + "." + str(subif_obj.subinterface_index)
        bridgeintf_path = f'.node{{.name=="{subif_obj.node}"}}.{subif_obj.operating_system}.network-instance{{.name=="{bridgeDomain}"}}.interface{{.name=="{nw_inst_intf_name}"}}'
        bridge_if_state = get_state_params(bridgeintf_path, ['oper-state', 'oper-down-reason'], False, ns=ns)
        sub_if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE] = ENUM_OPER_STATE_UNKNOWN
        if bridge_if_state is not None:  # pragma: no cover
            bridge_if_oper_state = bridge_if_state.get('oper-state', ENUM_OPER_STATE_DOWN)
            if bridge_if_oper_state == self.ENUM_NETINS_INTF_OPER_STATE_UP:
                bridge_if_oper_state = ENUM_OPER_STATE_UP
            else:
                bridge_if_oper_state = ENUM_OPER_STATE_DOWN
            sub_if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE] = bridge_if_oper_state
            sub_if_extra_params[TAG_OPER_DOWN_REASON] = bridge_if_state.get('oper-down-reason', '')
            if bridge_if_oper_state == ENUM_OPER_STATE_DOWN:
                bd_member_down_alarm = AlarmUtils.get_bridge_domain_member_down_alarms(bridge_domain=bridgeDomain, node=subif_obj.node)
                if bd_member_down_alarm is not None:
                    bridge_if_down_parent_alarms.append(bd_member_down_alarm)
                if sub_if_alarm_name is not None:
                    bridge_if_down_parent_alarms.append(sub_if_alarm_name)
        sub_if_extra_params[TAG_JSPATH] = bridgeintf_path
        sub_if_extra_params[TAG_PARENT_ALARMS] = bridge_if_down_parent_alarms
        return sub_if_state_obj, sub_if_extra_params


class SrosSubIfStateBase:
    ENUM_VPLS_SAP_OPER_STATE_UP = 'up'

    def handle_cr(self, schema, resource_name: str, bridgeDomain: str, subif_obj: api_vlanstate.Subinterface, ns=None):
        vlan_id = str(subif_obj.vlan_id)
        tag = vlan_id
        if vlan_id == 'any':
            tag = '*'
        elif vlan_id == 'untagged':
            tag = '0'
        else:
            # When vlanID is a range or comma-separated list (e.g. "10-20" or "5-100,350"),
            # the SAP was configured using a connection profile.  The cp_id allocated during
            # config is stored in subinterfaceIndex on the state object — use it directly.
            is_comma_list = ',' in vlan_id
            vlan_strs = [v.strip() for v in vlan_id.split(',')] if is_comma_list else [vlan_id]
            has_range = any('-' in v or (is_comma_list and v.isdigit()) for v in vlan_strs)
            if has_range:
                cp_id = subif_obj.subinterface_index
                tag = f'cp-{cp_id}'
        _path = f'service.vpls{{.service-name=="{bridgeDomain}"}}.sap{{.sap-id=="{subif_obj.node_interface}:{tag}"}}'
        state_jspath = f'.node{{.name=="{subif_obj.node}"}}.sros.state.{_path}'
        sub_if_state_obj = subif_obj.to_input()
        sub_if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE] = ENUM_OPER_STATE_UNKNOWN
        sub_if_state_params = {
            TAG_JSPATH: state_jspath
        }

        sub_if_state = get_state_params(state_jspath, ['oper-state', 'oper-flags'], False, ns=ns)
        if sub_if_state is not None:
            subif_oper_state = sub_if_state.get('oper-state', ENUM_OPER_STATE_DOWN)
            if subif_oper_state == self.ENUM_VPLS_SAP_OPER_STATE_UP:
                subif_oper_state = ENUM_OPER_STATE_UP
            else:
                subif_oper_state = ENUM_OPER_STATE_DOWN
            sub_if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE] = subif_oper_state
            sub_if_state_params[TAG_OPER_DOWN_REASON] = sub_if_state.get('oper-flags', '')

        sub_if_admin_state = get_state_params(f'.node{{.name=="{subif_obj.node}"}}.sros.configure.{_path}', ['admin-state'], False, ns=ns)
        if sub_if_admin_state is not None:
            sub_if_state_obj[api_vlan.constants.Y_ENABLED] = False if sub_if_admin_state.get('admin-state', 'disable') == 'disable' else True

        parent_alarms = []
        if sub_if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE] == ENUM_OPER_STATE_DOWN:
            bd_member_down_alarm = AlarmUtils.get_bridge_domain_member_down_alarms(bridge_domain=bridgeDomain, node=subif_obj.node)
            if bd_member_down_alarm is not None:
                parent_alarms.append(bd_member_down_alarm)
            sub_if_state_params[TAG_PARENT_ALARMS] = [bd_member_down_alarm] if bd_member_down_alarm is not None else None
            intf_member_down_alarm_name = get_intf_mem_down_alarm_name(node_name=subif_obj.node, intf_resource=subif_obj.interface_resource, intf_member_name=subif_obj.interface)
            if intf_member_down_alarm_name:
                parent_alarms.append(intf_member_down_alarm_name)
        sub_if_state_params[TAG_PARENT_ALARMS] = parent_alarms
        return sub_if_state_obj, sub_if_state_params


class EosSubIfBase:
    def create_subif_configs(self,
                             cr_prefix,
                             handle_uplink,
                             input_cr_name,
                             desc,
                             node_cr,
                             intf_infos,
                             bridge_domain,
                             vlan_id,
                             vlan_pool,
                             ingress_ref_map,
                             egress_ref_map,
                             mac_dd_action,
                             l2_mtu,
                             split_hor_grp):
        node_name = node_cr[Y_METADATA][Y_NAME]
        configs = []
        ret_subif_list = []

        # for each interface, create subinterface config.
        for intf_info in intf_infos:
            node_if_name = intf_info['nodeInterface']
            norm_if_name = intf_info['interface']
            vlan_id = self.set_vlan_config(vlan_id=vlan_id,
                                           vlan_pool=vlan_pool,
                                           alloc_key=f'{cr_prefix}-{input_cr_name}')

            if_path = f'.interfaces.interface{{.name=="{node_if_name}"}}'

            eth_if_cfg = {
                'config': {
                    'interface-mode': 'TRUNK',
                    'native-vlan': 1,
                    'trunk-vlans': [vlan_id]
                }
            }

            vlan_cfg = {
                'config': {
                    'vlan-id': vlan_id,
                    'name': bridge_domain,
                },
                'vlan-id': vlan_id
            }

            configs.append({
                "path": f'{if_path}.ethernet.switched-vlan',
                "config": json.dumps(eth_if_cfg),
                "operation": "Update"
            })

            configs.append({
                "path": f'.network-instances.network-instance{{.name=="default"}}.vlans.vlan{{.vlan-id=={vlan_id}}}',
                "config": json.dumps(vlan_cfg),
                "operation": "Create"
            })
            ret_subif_list.append({api_vlanstate.constants.Y_INTERFACE: norm_if_name,
                                   api_vlanstate.constants.Y_NODEINTERFACE: node_if_name,
                                   api_vlanstate.constants.Y_NODE: node_name,
                                   api_vlanstate.constants.Y_OPERATINGSYSTEM: PLATFORM_EOS,
                                   api_vlanstate.constants.Y_VLANID: vlan_id,
                                   api_vlanstate.constants.Y_INTERFACERESOURCE: intf_info['interfaceResource']
                                   })
            # create node config cr for vlan.
            eda.update_cr(
                schema=CONFIG_SCHEMA,
                name=f'{cr_prefix}-cfg-{input_cr_name}-{node_name}',
                spec={
                    'node-endpoint': node_name,
                    'configs': configs})

        return ret_subif_list

    def set_vlan_config(self, vlan_id, alloc_key, vlan_pool=None):
        if vlan_id == 'pool' and vlan_pool is None:
            raise e.InvalidInput('vlanIdPool is required to allocate vlanID from pool')
        if vlan_id == 'pool':
            vlan_pool_obj = ecfg.Pool(
                name=vlan_pool, scope=SCOPE_GLOBAL, type=ecfg.Pool.TYPE_INDEX)
            vlan_id = str(vlan_pool_obj.alloc(alloc_key))
            log_msg(f'Got VLAN allocation for {alloc_key}: {vlan_id}')

        vlan_strs = [v.strip() for v in vlan_id.split(',')] if ',' in vlan_id else [vlan_id]
        for vid in vlan_strs:
            if vid.isdigit():
                return vid
            elif vid == 'untagged':
                return "0"
            elif '-' in vid:
                v_range = vid.split('-')
                return v_range[0]
        return "0"


class EosSubIfStateBase:
    ENUM_INTERFACE_OPER_STATE_UP = 'UP'

    def handle_cr(self, schema, resource_name: str, bridgeDomain: str, subif_obj: api_vlanstate.Subinterface):
        sub_if_state_obj = subif_obj.to_input()
        sub_if_extra_params = {}
        path = f'.node{{.name=="{subif_obj.node}"}}.{subif_obj.operating_system}.interfaces.interface{{.name=="{subif_obj.node_interface}"}}.state'
        subintf_state = get_state_params(path, ['admin-status', 'oper-status', 'last-change'], False)
        operational_state = ENUM_OPER_STATE_UNKNOWN
        oper_down_reason = ''
        if subintf_state is not None:
            operational_state = subintf_state.get('oper-status', 'DOWN')
            if operational_state == self.ENUM_INTERFACE_OPER_STATE_UP:
                operational_state = ENUM_OPER_STATE_UP
            else:
                oper_down_reason = f'oper-state: {operational_state}'
                operational_state = ENUM_OPER_STATE_DOWN
                intf_member_down_alarm_name = get_intf_mem_down_alarm_name(node_name=subif_obj.node, intf_resource=subif_obj.interface_resource, intf_member_name=subif_obj.interface)
                sub_if_extra_params[TAG_PARENT_ALARMS] = [intf_member_down_alarm_name] if intf_member_down_alarm_name is not None else []
            last_change = subintf_state.get('last-change', None)
            if last_change is not None:
                sub_if_state_obj[api_vlan.constants.Y_LASTCHANGETIME] = get_timestamp_from_nanoseconds(last_change)
            sub_if_state_obj[api_vlan.constants.Y_ENABLED] = False if subintf_state.get('admin-status', 'DOWN') == 'DOWN' else True
        sub_if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE] = operational_state
        sub_if_extra_params[TAG_JSPATH] = path
        sub_if_extra_params[TAG_OPER_DOWN_REASON] = oper_down_reason
        return sub_if_state_obj, sub_if_extra_params


class NxosSubIfBase:
    def create_subif_configs(self,
                             cr_prefix,
                             handle_uplink,
                             input_cr_name,
                             desc,
                             node_cr,
                             intf_infos,
                             bridge_domain,
                             vlan_id,
                             vlan_pool,
                             ingress_ref_map,
                             egress_ref_map,
                             mac_dd_action,
                             l2_mtu,
                             split_hor_grp):
        node_name = node_cr[Y_METADATA][Y_NAME]
        configs = []
        ret_subif_list = []
        """
        vlan 304
            name vnet2-bd4

        interface Ethernet1/2
            switchport mode trunk
            switchport trunk allowed vlan 304
        """
        # for each interface, create subinterface config.
        for intf_info in intf_infos:
            node_if_name = intf_info['nodeInterface']
            norm_if_name = intf_info['interface']
            vlan_id = self.set_vlan_config(vlan_id=vlan_id,
                                           vlan_pool=vlan_pool,
                                           alloc_key=f'{cr_prefix}-{input_cr_name}')

            if_path = f'.System.intf-items.phys-items.PhysIf-list{{.id=="{node_if_name}"}}'
            eth_if_cfg = {
                'id': node_if_name,
                'mode': 'trunk'
            }

            configs.append({
                "path": if_path,
                "config": json.dumps(eth_if_cfg),
                "operation": "Update"
            })

            vlan_cfg = {
                'fabEncap': f'vlan-{vlan_id}',
                'id': vlan_id,
                'name': bridge_domain,
            }

            configs.append({
                "path": f'.System.bd-items.bd-items.BD-list{{.fabEncap=="vlan-{vlan_id}"}}',
                "config": json.dumps(vlan_cfg),
                "operation": "Create"
            })
            ret_subif_list.append({api_vlanstate.constants.Y_INTERFACE: norm_if_name,
                                   api_vlanstate.constants.Y_NODEINTERFACE: node_if_name,
                                   api_vlanstate.constants.Y_NODE: node_name,
                                   api_vlanstate.constants.Y_OPERATINGSYSTEM: PLATFORM_NXOS,
                                   api_vlanstate.constants.Y_VLANID: vlan_id,
                                   api_vlanstate.constants.Y_INTERFACERESOURCE: intf_info['interfaceResource']
                                   })
            # create node config cr for vlan.
            eda.update_cr(
                schema=CONFIG_SCHEMA,
                name=f'{cr_prefix}-cfg-{input_cr_name}-{node_name}',
                spec={
                    'node-endpoint': node_name,
                    'configs': configs})

        return ret_subif_list

    def set_vlan_config(self, vlan_id, alloc_key, vlan_pool=None):
        if vlan_id == 'pool' and vlan_pool is None:
            raise e.InvalidInput('vlanIdPool is required to allocate vlanID from pool')
        if vlan_id == 'pool':
            vlan_pool_obj = ecfg.Pool(
                name=vlan_pool, scope=SCOPE_GLOBAL, type=ecfg.Pool.TYPE_INDEX)
            vlan_id = str(vlan_pool_obj.alloc(alloc_key))
            log_msg(f'Got VLAN allocation for {alloc_key}: {vlan_id}')

        vlan_strs = [v.strip() for v in vlan_id.split(',')] if ',' in vlan_id else [vlan_id]
        for vid in vlan_strs:
            if vid.isdigit():
                return vid
            elif vid == 'untagged':
                return "0"
            elif '-' in vid:
                v_range = vid.split('-')
                return v_range[0]
        return "0"


class NxosSubIfStateBase:
    ENUM_PHYS_INTF_OPER_STATE_UP = 'up'
    # TODO: Currently, we treat link-up and unknown as down, is this the correct behavior?
    ENUM_PHYS_INTF_OPER_STATE_LINK_UP = 'link-up'
    ENUM_PHYS_INTF_OPER_STATE_LINK_UNKNOWN = 'unknown'

    def handle_cr(self, schema, resource_name: str, bridgeDomain: str, subif_obj: api_vlanstate.Subinterface):
        # for nxos, calculate state of subinterface from vlan (bd state) and physical interface state
        # hence, shutdown on vlan/BridgeDomainMember has no impact on subinterface.
        path = f'.node{{.name=="{subif_obj.node}"}}.nxos.System.intf-items.phys-items.PhysIf-list{{.id=="{subif_obj.node_interface}"}}.phys-items'
        sub_if_state_obj = subif_obj.to_input()
        sub_if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE] = ENUM_OPER_STATE_UNKNOWN
        sub_if_state_params = {
            TAG_JSPATH: path,
        }

        sub_if_state = get_state_params(path, ['adminSt', 'operSt', 'lastLinkStChg', 'operStQual'], False)
        if sub_if_state is not None:
            subif_oper_state = sub_if_state.get('operSt', ENUM_OPER_STATE_DOWN)
            if subif_oper_state == self.ENUM_PHYS_INTF_OPER_STATE_UP:
                subif_oper_state = ENUM_OPER_STATE_UP
            else:
                subif_oper_state = ENUM_OPER_STATE_DOWN
            sub_if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE] = subif_oper_state
            if sub_if_state_obj[api_vlan.constants.Y_OPERATIONALSTATE] == ENUM_OPER_STATE_DOWN:
                intf_member_down_alarm_name = get_intf_mem_down_alarm_name(node_name=subif_obj.node, intf_resource=subif_obj.interface_resource, intf_member_name=subif_obj.interface)
                sub_if_state_params[TAG_PARENT_ALARMS] = [intf_member_down_alarm_name] if intf_member_down_alarm_name is not None else []
            sub_if_state_obj[api_vlan.constants.Y_ENABLED] = False if sub_if_state.get('adminSt', ENUM_OPER_STATE_DOWN) == ENUM_OPER_STATE_DOWN else True
            sub_if_state_params[TAG_OPER_DOWN_REASON] = sub_if_state.get('operStQual', '')
            last_change = sub_if_state.get('lastLinkStChg', None)
            if last_change is not None:
                last_change = last_change.split('+')[0] + 'Z'
                sub_if_state_obj[api_vlan.constants.Y_LASTCHANGETIME] = get_normalized_timestamp(last_change)

        return sub_if_state_obj, sub_if_state_params
