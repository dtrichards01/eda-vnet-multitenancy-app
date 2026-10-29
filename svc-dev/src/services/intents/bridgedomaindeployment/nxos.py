
import eda_config as ecfg
import eda_common as eda
import utils.exceptions as e
from utils.schema import CONFIG_SCHEMA
from services.intents.common.utils import EdaUtils, NxosUtils
from common.constants import DEFAULT_RD
from services.intents.common.imports import (
    bridgedomaindeployment as api_bridgedomaindepl,
    bridgedomain as api_bridgedomain,
    vlanstate as api_vlanstate,
    bridgeinterfacestate as api_bridgeintfstate,
    Y_METADATA,
    Y_NAME
)


class NxosBaseConfigHandler:
    def handle_cr(self, cr_obj: api_bridgedomaindepl.BridgeDomainDeployment, node_cr, bd_cr_obj: api_bridgedomain.BridgeDomain, allocations: dict):
        node_name = node_cr[Y_METADATA][Y_NAME]
        configs = []
        # we need vlan-id from vlan associcated with bridgedomain for EOS deployment
        # Vlans are global config on EOS, vlan is l2-domain for EOS node.
        # EOS only support 1 vlan per bridge domain.
        if bd_cr_obj.spec.type == api_bridgedomain.ENUM_BRIDGEDOMAINSPEC_TYPE_EVPNMPLS:
            # not implemented yet
            raise e.InvalidInput('EVPNMPLS type is not implemented/supported for NXOS platform')
        selector = set()
        selector.add(f'spec.bridgeDomain={cr_obj.spec.bridge_domain}')
        vlan_ids = set()
        for vlan_state_cr in ecfg.list_crs(schema=api_vlanstate.VLANSTATE_SCHEMA, filter=list(selector)):
            vlan_state_obj = api_vlanstate.VLANState.from_input(vlan_state_cr)
            if vlan_state_obj.spec.subinterfaces and len(vlan_state_obj.spec.subinterfaces) > 0:
                for sub_if in vlan_state_obj.spec.subinterfaces:
                    if sub_if.node == node_name:
                        vlan_ids.add(sub_if.vlan_id)

        for bif_state_cr in ecfg.list_crs(schema=api_bridgeintfstate.BRIDGEINTERFACESTATE_SCHEMA, filter=list(selector)):
            bif_state_obj = api_bridgeintfstate.BridgeInterfaceState.from_input(bif_state_cr)
            if bif_state_obj.spec.subinterfaces and len(bif_state_obj.spec.subinterfaces) > 0:
                for sub_if in bif_state_obj.spec.subinterfaces:
                    if sub_if.node == node_name:
                        vlan_ids.add(sub_if.vlan_id)

        if len(vlan_ids) > 1:
            raise e.InvalidInput('multiple vlans are not supported for bridge domain for NXOS platform')

        if cr_obj.spec.type != api_bridgedomaindepl.ENUM_BRIDGEDOMAINDEPLOYMENTSPEC_TYPE_SIMPLE and bd_cr_obj.spec.type != api_bridgedomain.ENUM_BRIDGEDOMAINSPEC_TYPE_SIMPLE:
            vni = allocations['vni']
            evi = allocations['evi']

            import_target = f'route-target:as2-nn2:{DEFAULT_RD}:{evi}' if bd_cr_obj.spec.import_target is None else bd_cr_obj.spec.import_target
            export_target = f'route-target:as2-nn2:{DEFAULT_RD}:{evi}' if bd_cr_obj.spec.export_target is None else bd_cr_obj.spec.export_target

            vlan_vni = {list(vlan_ids)[0]: vni}
            system_ip = EdaUtils.get_system_if_ipv4_address(node_name=node_name)
            if not system_ip:
                raise e.InvalidInput('No IPv4 address found for system interface, needs to configure IPv4 address for system interface to use in route-distinguisher')
            NxosUtils.add_nw_vxlan_if_config(configs=configs, import_target=import_target, export_target=export_target, vlan_vni=vlan_vni, system_ip=system_ip)

        eda.update_cr(schema=CONFIG_SCHEMA,
                      name=f'bddcfg-{bd_cr_obj.metadata.name}-{node_name}',
                      spec={'node-endpoint': node_name, 'configs': configs})
