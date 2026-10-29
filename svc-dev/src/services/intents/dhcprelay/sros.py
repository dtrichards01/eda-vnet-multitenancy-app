#!/usr/bin/env python3
# import eda_config as ecfg
import eda_common as eda
import json
from utils.schema import CONFIG_SCHEMA
import utils.ip as iputils
from services.intents.common.utils import DHCPV4_OPTIONS, DHCPV6_OPTIONS, SROS_DHCPV4_OPTIONS_VAL, SROS_DHCPV6_OPTIONS_VAL
from services.intents.common.imports import (
    dhcprelay as api_dhcprelay,
)


class SrosBaseConfigHandler:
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
                            servers.append(iputils.compress_ipv6_address(svr) if is_ipv6_svr else svr)
                if cr_obj.spec.sub_options:
                    for opt in cr_obj.spec.sub_options:
                        if is_ipv4_address is True and DHCPV4_OPTIONS.get(opt, None):
                            options: dict[str, str] = dhcp_relay_cfg.setdefault('option-82', {})
                            options.setdefault(DHCPV4_OPTIONS.get(opt), SROS_DHCPV4_OPTIONS_VAL.get(opt, {}))
                        elif is_ipv4_address is False and DHCPV6_OPTIONS.get(opt, None):
                            options: dict[str, str] = dhcp_relay_cfg.setdefault('option', {})
                            options.setdefault(DHCPV6_OPTIONS.get(opt), SROS_DHCPV6_OPTIONS_VAL.get(opt, {}))
                if cr_obj.spec.gi_address is True:
                    if is_ipv4_address is True:
                        dhcp_relay_cfg.setdefault('gi-address', ip)
                    else:
                        dhcp_relay_cfg.setdefault('source-address', iputils.compress_ipv6_address(ip))

                ip_type = 'ipv4' if is_ipv4_address is True else 'ipv6'
                if len(servers) > 0:
                    ip_dhcp_path = 'ipv4.dhcp' if is_ipv4_address is True else 'ipv6.dhcp6.relay'
                    node_if_name = node_interface
                    if if_type == 'rtrif':
                        node_if_name = eda_if_name

                    configs.append({"path": f'.configure.service.vprn{{.service-name=="{router_name}"}}.interface{{.interface-name=="{node_if_name}"}}.{ip_dhcp_path}',
                                    "config": json.dumps(dhcp_relay_cfg),
                                    "operation": "Create"})
                else:
                    print(f"skipping DHCP relay config for [{ip_type}, {ip}, {eda_if_name}], no {ip_type} server configured.")

            eda.update_cr(schema=CONFIG_SCHEMA,
                          name=f'dhcp-relay-{if_type}-{eda_if_name}-{node_name}',
                          spec={'node-endpoint': node_name, 'configs': configs})
        else:
            print(f"skipping DHCP relay config for [{eda_if_name}], no primary address configured.")
