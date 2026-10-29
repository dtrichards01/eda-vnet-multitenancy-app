
from services.intents.common.utils import (
    ENUM_OPER_STATE_UP
)
from utils.state import get_state_params
from services.intents.bridgedomainstate.common import BridgeDomainStateData, BridgeDomainStateHandler
from services.intents.common.state import StateData
from services.intents.common.imports import (
    bridgedomainstate as bdstate,
)


class EosBaseStateHandler(BridgeDomainStateHandler):
    def handle_cr(self, cr_obj: bdstate.BridgeDomainState, node: str, vlan_ids: list) -> BridgeDomainStateData:
        node_os_path = f'.node{{.name=="{node}"}}.eos'
        nw_inst_path = 'network-instances.network-instance{.name=="default"}'
        vlan_path = f'vlans.vlan{{.vlan-id=={vlan_ids[0]}}}'
        bd_state_path = f'{node_os_path}.{nw_inst_path}.{vlan_path}.config'
        state_obj = BridgeDomainStateData(network_instance_state=StateData(jspath=bd_state_path))

        bd_state = get_state_params(bd_state_path, ['vlan-id'], False)
        if bd_state is not None:
            vlan_id = bd_state.get('vlan-id')
            if str(vlan_id) == vlan_ids[0]:
                state_obj.network_instance_state.oper_state = ENUM_OPER_STATE_UP
        return state_obj
