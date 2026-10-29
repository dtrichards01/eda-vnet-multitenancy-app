#!/usr/bin/env python3
import eda_state as estate
from services.intents.common.utils import (
    ENUM_OPER_STATE_DOWN,
    VNET_LABEL)
from utils.state import get_state_params
from services.intents.common.state import StateData
from services.intents.bridgedomainstate.common import (
    BridgeDomainStateData, BridgeDomainStateHandler, get_bridge_domain_member_down_alarm_name
)
from services.intents.common.imports import (
    bridgedomainstate as bdstate,
)


class NxosBaseStateHandler(BridgeDomainStateHandler):
    def handle_cr(self, cr_obj: bdstate.BridgeDomainState, node: str, vlan_ids: list) -> BridgeDomainStateData:
        # return None
        # use only vlan as bridgedomain name query state for nxos
        bd_state_path = f'.node{{.name=="{node}"}}.nxos.System.bd-items.bd-items.BD-list{{.fabEncap=="vlan-{vlan_ids[0]}"}}'
        self.subscribe_and_store_normdata(cr_obj=cr_obj, node=node, vlan_id=vlan_ids[0])
        state_obj = BridgeDomainStateData(network_instance_state=StateData(jspath=bd_state_path))
        bd_state = get_state_params(bd_state_path, ['operSt'], False)
        if bd_state is not None:
            state_obj.network_instance_state.oper_state = bd_state.get('operSt', ENUM_OPER_STATE_DOWN)

        if cr_obj.spec and cr_obj.spec.vni:
            vxlan_intf_state_path = f'.node{{.name=="{node}"}}.nxos.System.eps-items.epId-items.Ep-list{{.epId==1}}.nws-items.opervni-items.OperNw-list{{.vni=={cr_obj.spec.vni}}}'
            state_obj.vxlan_intf_state = StateData(jspath=vxlan_intf_state_path)
            vxlan_tunnel_state = get_state_params(vxlan_intf_state_path, ['state'], False)
            if vxlan_tunnel_state is not None:
                state_obj.vxlan_intf_state.oper_state = vxlan_tunnel_state.get('state', ENUM_OPER_STATE_DOWN).lower()
                if state_obj.vxlan_intf_state.oper_state == ENUM_OPER_STATE_DOWN and state_obj.network_instance_state.oper_state == ENUM_OPER_STATE_DOWN:
                    bd_member_down_alarm = get_bridge_domain_member_down_alarm_name(cr_name=cr_obj.metadata.name, node_name=node)
                    state_obj.vxlan_intf_state.parent_alarms = [bd_member_down_alarm]

        return state_obj

    def subscribe_and_store_normdata(self, cr_obj: bdstate.BridgeDomainState, node: str, vlan_id: str):
        bd_name = cr_obj.metadata.name
        eda_path_pfx = f'.node{{.name=="{node}"}}.normal.services_eda_nokia_com.v2.bridgedomain{{.name=="{bd_name}"}}'
        state_path_pfx = f'.node{{.name=="{node}"}}.nxos.System.mac-items.table-items.vlan-items.MacAddressEntry-list'

        # activeEntries for bridgedomain
        mac_table = get_state_params(state_path_pfx, ['**'], True)
        vlan_str_to_match = f'vlan=vlan-{vlan_id}'
        mac_count = 0
        for mac_entry in mac_table:
            path = mac_entry['path']
            if vlan_str_to_match in path:
                mac_count += 1

        valuestr = {'activeEntries': mac_count, 'totalEntries': mac_count}
        if cr_obj.metadata.labels is not None and cr_obj.metadata.labels.get(VNET_LABEL, None) is not None:
            valuestr['virtualNetwork'] = cr_obj.metadata.labels.get(VNET_LABEL)
        estate.update_db(path=f'{eda_path_pfx}.statistics', value=valuestr)

        # # duplicate macs detection
        # dup_macs = get_state_params(f'{state_path_pfx}.duplicate-entries.mac', ['address', 'dup-detect-time'], True)
        # for dup_mac in dup_macs:
        #     address = get_val_for_first_key(dup_mac['path'], "address")
        #     last_upd = dup_mac['value']['dup-detect-time']
        #     pathstr = f'{eda_path_pfx}.duplicateMacEntry{{.address=="{address}"}}'
        #     valuestr = {'detectionTime': last_upd}
        #     if cr_obj.metadata.labels is not None and cr_obj.metadata.labels.get(VNET_LABEL, None) is not None:
        #         valuestr['virtualNetwork'] = cr_obj.metadata.labels.get(VNET_LABEL)
        #     estate.update_db(path=pathstr, value=valuestr)
