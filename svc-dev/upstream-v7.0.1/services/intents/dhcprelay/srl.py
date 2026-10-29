#!/usr/bin/env python3
# import eda_config as ecfg
import eda_common as eda
import eda_config as ecfg
import utils.exceptions as e
from utils.schema import CONFIG_SCHEMA
import json
import utils.ip as iputils
from services.intents.common.utils import DHCPV4_OPTIONS, DHCPV6_OPTIONS
from services.intents.common.imports import (
    dhcprelay as api_dhcprelay,
    routerstate as api_routerstate,
)


class SrlBaseConfigHandler:
    def handle_cr(self, cr_obj: api_dhcprelay.DHCPRelay,
                  node_name: str,
                  node_interface: str,
                  subInterfaceIndex: int,
                  ip_addresses: list,
                  router_name: str,
                  eda_if_name: str,
                  if_type: str):
        if len(ip_addresses) > 0:
            configs = []
            for ip in ip_addresses:
                is_ipv4_address = iputils.is_ipv4(ip)
                dhcp_relay_cfg = {'admin-state': 'enable'}
                servers: list[str] = dhcp_relay_cfg.setdefault('server', [])
                if cr_obj.spec.servers:
                    for svr in cr_obj.spec.servers:
                        is_ipv4_svr = iputils.is_ipv4(svr)
                        is_ipv6_svr = iputils.is_ipv6(svr)
                        if (is_ipv4_address is True and is_ipv4_svr is True) or (is_ipv4_address is False and is_ipv6_svr is True) or (is_ipv4_svr is False and is_ipv6_svr is False):
                            servers.append(svr)
                if cr_obj.spec.sub_options:
                    options: list[str] = dhcp_relay_cfg.setdefault('option', [])
                    for opt in cr_obj.spec.sub_options:
                        if is_ipv4_address is True and DHCPV4_OPTIONS.get(opt, None):
                            options.append(DHCPV4_OPTIONS.get(opt))
                        elif is_ipv4_address is False and DHCPV6_OPTIONS.get(opt, None):
                            options.append(DHCPV6_OPTIONS.get(opt))
                if cr_obj.spec.gi_address is True:
                    if is_ipv4_address is True:
                        dhcp_relay_cfg.setdefault('gi-address', ip)
                    else:
                        dhcp_relay_cfg.setdefault('source-address', ip)
                if cr_obj.spec.router:
                    rtr_state_cr = ecfg.get_cr(schema=api_routerstate.ROUTERSTATE_SCHEMA, name=cr_obj.spec.router)
                    if not rtr_state_cr:  # pragma: no cover
                        raise e.MissingDependency(type='RouterState', name=cr_obj.spec.router)
                    rtr_state_cr_obj = api_routerstate.RouterState.from_input(rtr_state_cr)
                    dhcp_relay_cfg.setdefault('network-instance', rtr_state_cr_obj.spec.configured_name)
                else:
                    # get router from irb or routed interface.
                    dhcp_relay_cfg.setdefault('network-instance', router_name)

                ip_type = 'ipv4' if is_ipv4_address is True else 'ipv6'
                if len(servers) > 0:
                    configs.append({"path": f'.interface{{.name=="{node_interface}"}}.subinterface{{.index=={subInterfaceIndex}}}.{ip_type}.dhcp-relay',
                                    "config": json.dumps(dhcp_relay_cfg),
                                    "operation": "Create"})
                else:
                    print(f"skipping DHCP relay config for [{ip_type}, {ip}, {eda_if_name}], no {ip_type} server configured.")

            eda.update_cr(schema=CONFIG_SCHEMA,
                          name=f'dhcp-relay-{if_type}-{eda_if_name}-{node_name}',
                          spec={'node-endpoint': node_name, 'configs': configs})
        else:
            print(f"skipping DHCP relay config for [{eda_if_name}], no primary address configured.")
