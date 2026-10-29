#!/usr/bin/env python3
"""Unit tests for EDA interfaces"""

from utils import interface
from common.constants import PLATFORM_SRL, PLATFORM_EOS, PLATFORM_NXOS, PLATFORM_SROS

INPUT_INTERFACE_NAME = "dut1-ethernet-1/1"
INPUT_SUBINTERFACE_NAME = "subif0"
INPUT_LAG_NAME = "lag-lagexample"


def test_get_human_readable_speed():
    """Sanity test for function get_human_readable_speed"""
    assert interface.get_human_readable_speed(0) == "N/A"
    assert interface.get_human_readable_speed(100000000000) == "100G"
    assert interface.get_human_readable_speed(10000000000) == "10G"
    assert interface.get_human_readable_speed(1000000000) == "1G"
    assert interface.get_human_readable_speed(1000000) == "1M"
    assert interface.get_human_readable_speed(1000) == "1K"
    assert interface.get_human_readable_speed(100) == "100"


def test_get_normalized_speed():
    """Sanity test for function get_normalized_speed"""
    assert interface.get_normalized_speed("1G", "srl") == 1000000000
    assert interface.get_normalized_speed("10G", "srl") == 10000000000
    assert interface.get_normalized_speed("100G", "srl") == 100000000000
    assert interface.get_normalized_speed("1000", "sros") == 1000000000
    assert interface.get_normalized_speed("10000", "sros") == 10000000000
    assert interface.get_normalized_speed("100000", "sros") == 100000000000
    assert interface.get_normalized_speed("1G", "nxos") == 1000000000
    assert interface.get_normalized_speed("SPEED_10MB", "eos") == 10000000
    assert interface.get_normalized_speed("SPEED_1GB", "eos") == 1000000000


def test__normalize_implicit_mda_a():
    """_normalize_implicit_mda_a strips explicit 'a' MDA-1 slot for single-MDA platforms."""
    # Short (implicit) forms are returned unchanged.
    assert interface._normalize_implicit_mda_a('ethernet-1-1') == 'ethernet-1-1'
    assert interface._normalize_implicit_mda_a('ethernet-2-10') == 'ethernet-2-10'
    assert interface._normalize_implicit_mda_a('ethernet-1-1-1') == 'ethernet-1-1-1'
    assert interface._normalize_implicit_mda_a('ethernet-1-2-1') == 'ethernet-1-2-1'
    # Explicit 'a' is stripped.
    assert interface._normalize_implicit_mda_a('ethernet-1-a-1') == 'ethernet-1-1'
    assert interface._normalize_implicit_mda_a('ethernet-2-a-10') == 'ethernet-2-10'
    assert interface._normalize_implicit_mda_a('ethernet-1-a-1-1') == 'ethernet-1-1-1'
    assert interface._normalize_implicit_mda_a('ethernet-1-a-2-1') == 'ethernet-1-2-1'
    # Other MDA letters are left untouched (future multi-MDA).
    assert interface._normalize_implicit_mda_a('ethernet-1-b-1') == 'ethernet-1-b-1'
    assert interface._normalize_implicit_mda_a('ethernet-2-b-1-1') == 'ethernet-2-b-1-1'
    # SROS xiom form — 'a' is at parts[3], not parts[2]; must not be stripped.
    assert interface._normalize_implicit_mda_a('ethernet-1-1-a-1') == 'ethernet-1-1-a-1'
    # Non-ethernet names pass through.
    assert interface._normalize_implicit_mda_a('lag-10') == 'lag-10'
    assert interface._normalize_implicit_mda_a('system0') == 'system0'


def test_to_srl_interface():
    """Sanity test for function to_srl_interface """
    itf_tuple = interface.to_srl_interface('ethernet-1-1', None)
    assert itf_tuple[0] == 'ethernet-1/1'
    assert itf_tuple[1] == '.interface{.name=="ethernet-1/1"}'
    itf_tuple = interface.to_srl_interface('ethernet-2-10', None)
    assert itf_tuple[0] == 'ethernet-2/10'
    assert itf_tuple[1] == '.interface{.name=="ethernet-2/10"}'
    itf_tuple = interface.to_srl_interface('ethernet-1-1-1', None)
    assert itf_tuple[0] == 'ethernet-1/1/1'
    assert itf_tuple[1] == '.interface{.name=="ethernet-1/1/1"}'
    itf_tuple = interface.to_srl_interface('ethernet-2-2-1', None)
    assert itf_tuple[0] == 'ethernet-2/2/1'
    assert itf_tuple[1] == '.interface{.name=="ethernet-2/2/1"}'
    itf_tuple = interface.to_srl_interface('system0', None)
    assert itf_tuple[0] == 'system0'
    assert itf_tuple[1] == '.interface{.name=="system0"}'
    itf_tuple = interface.to_srl_interface('lag10', None)
    assert itf_tuple[0] == 'lag10'
    assert itf_tuple[1] == '.interface{.name=="lag10"}'
    # Explicit 'a' MDA slot is equivalent to the implicit short form.
    itf_tuple = interface.to_srl_interface('ethernet-1-a-1', None)
    assert itf_tuple[0] == 'ethernet-1/1'
    assert itf_tuple[1] == '.interface{.name=="ethernet-1/1"}'
    itf_tuple = interface.to_srl_interface('ethernet-1-a-1-1', None)
    assert itf_tuple[0] == 'ethernet-1/1/1'
    assert itf_tuple[1] == '.interface{.name=="ethernet-1/1/1"}'
    itf_tuple = interface.to_srl_interface('ethernet-1-a-2-1', None)
    assert itf_tuple[0] == 'ethernet-1/2/1'
    assert itf_tuple[1] == '.interface{.name=="ethernet-1/2/1"}'


def test_to_eos_interface():
    """Sanity test for function to_eos_interface"""
    itf_tuple = interface.to_eos_interface('ethernet-1-1', None)
    assert itf_tuple[0] == 'Ethernet1/1'
    assert itf_tuple[1] == '.interfaces.interface{.name=="Ethernet1/1"}'
    itf_tuple = interface.to_eos_interface('ethernet-2-10', None)
    assert itf_tuple[0] == 'Ethernet2/10'
    assert itf_tuple[1] == '.interfaces.interface{.name=="Ethernet2/10"}'
    itf_tuple = interface.to_eos_interface('lag-5', None)
    assert itf_tuple[0] == 'Port-Channel5'
    # Explicit 'a' MDA slot is equivalent to the implicit short form.
    itf_tuple = interface.to_eos_interface('ethernet-1-a-1', None)
    assert itf_tuple[0] == 'Ethernet1/1'
    assert itf_tuple[1] == '.interfaces.interface{.name=="Ethernet1/1"}'
    itf_tuple = interface.to_eos_interface('ethernet-2-a-10', None)
    assert itf_tuple[0] == 'Ethernet2/10'
    assert itf_tuple[1] == '.interfaces.interface{.name=="Ethernet2/10"}'


def test_to_nxos_interface():
    """Sanity test for function to_nxos_interface"""
    itf_tuple = interface.to_nxos_interface('ethernet-1-1', None)
    assert itf_tuple[0] == 'eth1/1'
    assert itf_tuple[1] == '.System.intf-items.phys-items.PhysIf-list{.id=="eth1/1"}'
    itf_tuple = interface.to_nxos_interface('ethernet-2-10', None)
    assert itf_tuple[0] == 'eth2/10'
    assert itf_tuple[1] == '.System.intf-items.phys-items.PhysIf-list{.id=="eth2/10"}'
    itf_tuple = interface.to_nxos_interface('lag-5', None)
    assert itf_tuple[0] == 'po5'
    # Explicit 'a' MDA slot is equivalent to the implicit short form.
    itf_tuple = interface.to_nxos_interface('ethernet-1-a-1', None)
    assert itf_tuple[0] == 'eth1/1'
    assert itf_tuple[1] == '.System.intf-items.phys-items.PhysIf-list{.id=="eth1/1"}'
    itf_tuple = interface.to_nxos_interface('ethernet-2-a-10', None)
    assert itf_tuple[0] == 'eth2/10'
    assert itf_tuple[1] == '.System.intf-items.phys-items.PhysIf-list{.id=="eth2/10"}'


def test_to_iosxr_interface():
    """Sanity test for function to_iosxr_interface """
    itf_tuple = interface.to_iosxr_interface('ethernet-1-1', None)
    assert itf_tuple[0] == 'GigabitEthernet0/0/0/0'
    assert itf_tuple[1] == '.interfaces.interface{.name=="GigabitEthernet0/0/0/0"}'
    itf_tuple = interface.to_iosxr_interface('ethernet-2-10', None)
    assert itf_tuple[0] == 'GigabitEthernet0/1/0/9'
    assert itf_tuple[1] == '.interfaces.interface{.name=="GigabitEthernet0/1/0/9"}'
    itf_tuple = interface.to_iosxr_interface('system0', None)
    assert itf_tuple[0] == 'Loopback0'
    assert itf_tuple[1] == '.interfaces.interface{.name=="Loopback0"}'
    # Explicit 'a' MDA slot is equivalent to the implicit short form.
    itf_tuple = interface.to_iosxr_interface('ethernet-1-a-1', None)
    assert itf_tuple[0] == 'GigabitEthernet0/0/0/0'
    assert itf_tuple[1] == '.interfaces.interface{.name=="GigabitEthernet0/0/0/0"}'
    itf_tuple = interface.to_iosxr_interface('ethernet-2-a-10', None)
    assert itf_tuple[0] == 'GigabitEthernet0/1/0/9'
    assert itf_tuple[1] == '.interfaces.interface{.name=="GigabitEthernet0/1/0/9"}'


def test_to_sros_interface():
    """Sanity test for function to_sros_interface """
    itf_tuple = interface.to_sros_interface('ethernet-1-1', None)
    assert itf_tuple[0] == '1/1/1'
    assert itf_tuple[1] == '.configure.port{.port-id=="1/1/1"}'

    itf_tuple = interface.to_sros_interface('ethernet-2-10', None)
    assert itf_tuple[0] == '2/1/10'
    assert itf_tuple[1] == '.configure.port{.port-id=="2/1/10"}'

    itf_tuple = interface.to_sros_interface('ethernet-2-b-10', None)
    assert itf_tuple[0] == '2/2/10'
    assert itf_tuple[1] == '.configure.port{.port-id=="2/2/10"}'

    itf_tuple = interface.to_sros_interface('ethernet-1-1-1', None)
    assert itf_tuple[0] == '1/1/c1/1'
    assert itf_tuple[1] == '.configure.port{.port-id=="1/1/c1/1"}'

    itf_tuple = interface.to_sros_interface('ethernet-1-4-1', None)
    assert itf_tuple[0] == '1/1/c4/1'
    assert itf_tuple[1] == '.configure.port{.port-id=="1/1/c4/1"}'

    itf_tuple = interface.to_sros_interface('ethernet-2-2-1', None)
    assert itf_tuple[0] == '2/1/c2/1'
    assert itf_tuple[1] == '.configure.port{.port-id=="2/1/c2/1"}'

    itf_tuple = interface.to_sros_interface('ethernet-2-b-1-1', None)
    assert itf_tuple[0] == '2/2/c1/1'
    assert itf_tuple[1] == '.configure.port{.port-id=="2/2/c1/1"}'

    itf_tuple = interface.to_sros_interface('lag-10', None)
    assert itf_tuple[0] == 'lag-10'
    assert itf_tuple[1] == '.configure.lag{.lag-name=="lag-10"}'

    itf_tuple = interface.to_sros_interface('system0', None)
    assert itf_tuple[0] == 'system'
    assert itf_tuple[1] == '.configure.router{.router-name=="Base"}.interface{.interface-name=="system"}'

    itf_tuple = interface.to_sros_interface('ethernet-1-1-a-1', None)
    assert itf_tuple[0] == '1/x1/1/1'

    itf_tuple = interface.to_sros_interface('ethernet-2-2-b-10', None)
    assert itf_tuple[0] == '2/x2/2/10'

    itf_tuple = interface.to_sros_interface('ethernet-1-1-b-2-8', None)
    assert itf_tuple[0] == '1/x1/2/c2/8'

    itf_tuple = interface.to_sros_interface('ethernet-2-2-a-3-8', None)
    assert itf_tuple[0] == '2/x2/1/c3/8'


def test_get_lag_name():
    """Sanity test for function get_lag_name """
    assert interface.get_lag_name(20, PLATFORM_SRL) == "lag20"
    assert interface.get_lag_name(20, PLATFORM_SROS) == "lag-20"
    assert interface.get_lag_name(20, PLATFORM_EOS) == "Port-Channel20"
    assert interface.get_lag_name(20, PLATFORM_NXOS) == "po20"


def test_eda_interface_aliases():
    """eda_interface_aliases returns both short and long MDA-1 forms for SROS.

    SROS MDA slot 1 ('a') is implicit: ethernet-{lc}-{port} and
    ethernet-{lc}-a-{port} denote the same physical port.  The same applies
    to breakout connectors: ethernet-{lc}-{br}-{port} ↔
    ethernet-{lc}-a-{br}-{port}.  Non-MDA-1 and xiom patterns must return
    a singleton (no alias).
    """
    # Non-breakout MDA-1: short form ↔ long form
    assert interface.eda_interface_aliases('ethernet-1-1') == frozenset({'ethernet-1-1', 'ethernet-1-a-1'})
    assert interface.eda_interface_aliases('ethernet-1-a-1') == frozenset({'ethernet-1-1', 'ethernet-1-a-1'})
    assert interface.eda_interface_aliases('ethernet-2-10') == frozenset({'ethernet-2-10', 'ethernet-2-a-10'})
    assert interface.eda_interface_aliases('ethernet-2-a-10') == frozenset({'ethernet-2-10', 'ethernet-2-a-10'})

    # Breakout MDA-1: short form ↔ long form (DTS-512658 case)
    assert interface.eda_interface_aliases('ethernet-1-1-1') == frozenset({'ethernet-1-1-1', 'ethernet-1-a-1-1'})
    assert interface.eda_interface_aliases('ethernet-1-a-1-1') == frozenset({'ethernet-1-1-1', 'ethernet-1-a-1-1'})
    assert interface.eda_interface_aliases('ethernet-2-2-1') == frozenset({'ethernet-2-2-1', 'ethernet-2-a-2-1'})
    assert interface.eda_interface_aliases('ethernet-2-a-2-1') == frozenset({'ethernet-2-2-1', 'ethernet-2-a-2-1'})

    # MDA letter other than 'a' — no alias
    assert interface.eda_interface_aliases('ethernet-1-b-1') == frozenset({'ethernet-1-b-1'})
    assert interface.eda_interface_aliases('ethernet-2-b-1-1') == frozenset({'ethernet-2-b-1-1'})

    # Xiom form (digit at parts[2], letter at parts[3]) — no alias
    assert interface.eda_interface_aliases('ethernet-1-1-a-1') == frozenset({'ethernet-1-1-a-1'})
    assert interface.eda_interface_aliases('ethernet-1-1-b-2-8') == frozenset({'ethernet-1-1-b-2-8'})

    # Non-ethernet names — singleton pass-through
    assert interface.eda_interface_aliases('lag-10') == frozenset({'lag-10'})
    assert interface.eda_interface_aliases('system') == frozenset({'system'})


if __name__ == "__main__":
    test_get_human_readable_speed()
    test_get_normalized_speed()
    test__normalize_implicit_mda_a()
    test_to_srl_interface()
    test_to_eos_interface()
    test_to_nxos_interface()
    test_to_iosxr_interface()
    test_to_sros_interface()
    test_get_lag_name()
    test_eda_interface_aliases()
