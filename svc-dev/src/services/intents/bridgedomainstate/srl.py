#!/usr/bin/env python3
import eda_state as estate
from services.intents.common.utils import (
    VNET_LABEL, ENUM_OPER_STATE_DOWN, EdaUtils
)
from common.constants import DEFAULT_VXLAN_IF_INDEX
from utils.state import get_state_params, list_db_ns
from utils.paths import get_val_for_first_key
from services.intents.common.state import StateData
from services.intents.bridgedomainstate.common import (
    BridgeDomainStateData, BridgeDomainStateHandler, get_bridge_domain_member_down_alarm_name
)
from services.intents.common.imports import (
    bridgedomainstate as bdstate,
)


class SrlBaseStateHandler(BridgeDomainStateHandler):
    def handle_cr(self, cr_obj: bdstate.BridgeDomainState, node: str, vlan_ids: list, ns=None) -> BridgeDomainStateData:
        bd_name = cr_obj.metadata.name
        bd_configured_name = cr_obj.spec.configured_name
        self.subscribe_and_store_normdata(cr_obj=cr_obj, node=node, ns=ns)
        bd_state_path = f'.node{{.name=="{node}"}}.srl.network-instance{{.name=="{bd_configured_name}"}}'
        state_obj = BridgeDomainStateData(network_instance_state=StateData(jspath=bd_state_path))
        bd_state = None
        try:
            bd_state = next(list_db_ns(ns=ns, 
                path=bd_state_path,
                fields=[
                    'oper-state',
                    'oper-down-reason'
                ]
            ))
        except Exception as e:  # pragma: no cover
            print('exception...', e)
        if bd_state is not None:
            value = bd_state['value']
            state_obj.network_instance_state.oper_state = value.get('oper-state', ENUM_OPER_STATE_DOWN)
            state_obj.network_instance_state.oper_down_reason = value.get('oper-down-reason', '')

        if cr_obj.spec and cr_obj.spec.tunnel_index:
            vxlan_intf_name = f'vxlan{DEFAULT_VXLAN_IF_INDEX}.{cr_obj.spec.tunnel_index}'
            vxlan_intf_state_path = f'.node{{.name=="{node}"}}.srl.network-instance{{.name=="{bd_configured_name}"}}.vxlan-interface{{.name=="{vxlan_intf_name}"}}'
            state_obj.vxlan_intf_state = StateData(jspath=vxlan_intf_state_path)
            vxlan_tunnel_state = None
            try:
                vxlan_tunnel_state = next(list_db_ns(ns=ns, 
                    path=vxlan_intf_state_path,
                    fields=[
                        'oper-state',
                        'oper-down-reason'
                    ]
                ))
            except Exception as e:  # pragma: no cover
                print('exception...', e)
            if vxlan_tunnel_state is not None:
                state_obj.vxlan_intf_state.oper_state = vxlan_tunnel_state['value'].get('oper-state', ENUM_OPER_STATE_DOWN)
                state_obj.vxlan_intf_state.oper_down_reason = vxlan_tunnel_state['value'].get('oper-down-reason', '')
                if state_obj.vxlan_intf_state.oper_state == ENUM_OPER_STATE_DOWN and state_obj.network_instance_state.oper_state == ENUM_OPER_STATE_DOWN:
                    bd_member_down_alarm = get_bridge_domain_member_down_alarm_name(cr_name=bd_name, node_name=node)
                    state_obj.vxlan_intf_state.parent_alarms = [bd_member_down_alarm]

        return state_obj

    def subscribe_and_store_normdata(self, cr_obj: bdstate.BridgeDomainState, node: str, ns=None):
        bd_name = cr_obj.metadata.name
        bd_configured_name = cr_obj.spec.configured_name
        eda_path_pfx = f'.node{{.name=="{node}"}}.normal.services_eda_nokia_com.v2.bridgedomain{{.name=="{bd_name}"}}'
        state_path_pfx = f'.node{{.name=="{node}"}}.srl.network-instance{{.name=="{bd_configured_name}"}}.bridge-table'

        # activeEntries for bridgedomain
        path_state = get_state_params(f'{state_path_pfx}.statistics', ['active-entries', 'total-entries'], False, ns=ns)
        active_entries = 0
        total_entries = 0
        if path_state is not None:
            active_entries = path_state.get('active-entries', 0)
            total_entries = path_state.get('total-entries', 0)
        valuestr = {'activeEntries': active_entries, 'totalEntries': total_entries}
        if cr_obj.metadata.labels is not None and cr_obj.metadata.labels.get(VNET_LABEL, None) is not None:
            valuestr['virtualNetwork'] = cr_obj.metadata.labels.get(VNET_LABEL)
        estate.update_db(path=f'{eda_path_pfx}.statistics', value=valuestr)

        # duplicate macs detection
        dup_macs = get_state_params(f'{state_path_pfx}.duplicate-entries.mac', ['address', 'dup-detect-time'], True, ns=ns)
        for dup_mac in dup_macs:
            address = get_val_for_first_key(dup_mac['path'], "address")
            last_upd = dup_mac['value']['dup-detect-time']
            pathstr = f'{eda_path_pfx}.duplicateMacEntry{{.address=="{address}"}}'
            valuestr = {'detectionTime': last_upd}
            if cr_obj.metadata.labels is not None and cr_obj.metadata.labels.get(VNET_LABEL, None) is not None:
                valuestr['virtualNetwork'] = cr_obj.metadata.labels.get(VNET_LABEL)
            estate.update_db(path=pathstr, value=valuestr)
