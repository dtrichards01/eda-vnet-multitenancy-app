import utils.exceptions as e
import utils.ip as iputils
from utils.copy import json_deep_copy
import eda_config as ecfg
from filters.intents.common.imports import (
    filterscommon as api_filterscommon,
    filter as api_filter,
    prefixset as api_ps,
)

# CRD defines tcpFlags as a string containing logical expression.
# Individual flag names must still abide by these enums.
ENUM_TCPFLAGS_ACK = 'ACK'
ENUM_TCPFLAGS_SYN = 'SYN'
ENUM_TCPFLAGS_FIN = 'FIN'
ENUM_TCPFLAGS_RST = 'RST'
ENUM_TCPFLAGS_PSH = 'PSH'
ENUM_TCPFLAGS_URG = 'URG'
ENUM_TCPFLAG_ECE = 'ECE'
ENUM_TCPFLAG_CWR = 'CWR'
ENUM_TCPFLAG_NS = 'NS'
ENUM_TCPFLAG_EST = 'EST'
ENUM_TCPFLAG_REV = 'REV'

SRL_OPERATORS = {
    None: 'eq',
    api_filterscommon.ENUM_IPENTRYCOMMON_SOURCE_PORT_OPERATOR_EQUALS: 'eq',
    api_filterscommon.ENUM_IPENTRYCOMMON_SOURCE_PORT_OPERATOR_GREATEROREQUALS: 'ge',
    api_filterscommon.ENUM_IPENTRYCOMMON_SOURCE_PORT_OPERATOR_LESSOREQUALS: 'le'
}

SROS_OPERATORS = {
    None: 'eq',
    api_filterscommon.ENUM_IPENTRYCOMMON_SOURCE_PORT_OPERATOR_EQUALS: 'eq',
    api_filterscommon.ENUM_IPENTRYCOMMON_SOURCE_PORT_OPERATOR_GREATEROREQUALS: 'gt',
    api_filterscommon.ENUM_IPENTRYCOMMON_SOURCE_PORT_OPERATOR_LESSOREQUALS: 'lt'
}

IPV4_ONLY_ICMP_NAMES = [
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_SOURCEQUENCH,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_TIMESTAMP,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_TIMESTAMPREPLY
]

IPV6_ONLY_ICMP_NAMES = [
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_MCASTRTRADV,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_MCASTRTRSOLICIT,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_MCASTRTRTERM,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_MLDDONE,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_MLDQUERY,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_MLDREPORT,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_MLDV2,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_NEIGHBORADVERTISE,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_NEIGHBORSOLICIT,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_NODEINFOQUERY,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_NODEINFORESPONSE,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_PACKETTOOBIG,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_ROUTERRENUMBER
]

IPV4_ONLY_PROTOCOL_NAMES = [
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_ICMP,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_IPV4
]

IPV6_ONLY_PROTOCOL_NAMES = [
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_ICMP6,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_IPV6,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_IPV6_DEST_OPTS,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_IPV6_HOP
]

SRL_ETHER_TYPES = {
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_ARP: 'arp',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_AUTHENTICATION8021X: '8021x-authentication',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_ETHOAM: 'eth-oam',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_FCOE: 'fcoe',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_FCOEINITIALIZATION: 'fcoe-initialization',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_FLOWCONTROL: 'flow-control',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_IPV4: 'ipv4',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_IPV6: 'ipv6',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_LACP: 'lacp',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_LLDP: 'lldp',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_MACSEC: 'macsec',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_MPLSMULTICAST: 'mpls-multicast',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_MPLSUNICAST: 'mpls-unicast',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_PBB: 'pbb',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_PPPOEDISCOVERY: 'pppoe-discovery',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_PPPOESESSION: 'pppoe-session',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_PTP: 'ptp',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_ROCE: 'roce'
}

SRL_ICMP_NAMES = {
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_DESTUNREACHABLE: 'dest-unreachable',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_ECHO: 'echo',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_ECHOREQUEST: 'echo',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_ECHOREPLY: 'echo-reply',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_PARAMPROBLEM: 'param-problem',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_REDIRECT: 'redirect',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_ROUTERADVERTISE: 'router-advertise',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_ROUTERSOLICIT: 'router-solicit',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_SOURCEQUENCH: 'source-quench',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_TIMEEXCEEDED: 'time-exceeded',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_TIMESTAMP: 'timestamp',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_TIMESTAMPREPLY: 'timestamp-reply'
}

SRL_ICMP6_NAMES = {
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_DESTUNREACHABLE: 'dest-unreachable',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_ECHOREPLY: 'echo-reply',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_ECHO: 'echo-request',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_ECHOREQUEST: 'echo-request',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_MCASTRTRADV: 'mcast-rtr-adv',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_MCASTRTRSOLICIT: 'mcast-rtr-solicit',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_MCASTRTRTERM: 'mcast-rtr-term',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_MLDDONE: 'mld-done',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_MLDQUERY: 'mld-query',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_MLDREPORT: 'mld-report',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_MLDV2: 'mld-v2',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_NEIGHBORADVERTISE: 'neighbor-advertise',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_NEIGHBORSOLICIT: 'neighbor-solicit',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_NODEINFOQUERY: 'node-info-query',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_NODEINFORESPONSE: 'node-info-response',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_PACKETTOOBIG: 'packet-too-big',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_PARAMPROBLEM: 'param-problem',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_REDIRECT: 'redirect',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_ROUTERRENUMBER: 'router-renumber',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_ROUTERADVERTISE: 'router-advertise',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_ROUTERSOLICIT: 'router-solicit',
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_TIMEEXCEEDED: 'time-exceeded'
}

SROS_PORT_NAMES = {
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_ACAP: 674,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_AFP_TCP: 548,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_ARNS: 384,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_ASF_RMCP: 623,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_ASHARE: 311,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_ATALK_RM: 201,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_AURP: 387,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_AUTH: 113,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_BFD: 3784,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_BFD_ECHO: 3785,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_BFTP: 152,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_BGMP: 264,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_BGP: 179,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_BOOTPC: 68,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_BOOTPS: 67,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_CCSO_NS: 105,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_CHARGEN: 19,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_CISCO_TDP: 711,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_CITADEL: 504,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_CLEARCASE: 371,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_COMMERCE: 542,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_COURIER: 530,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_DAYTIME: 13,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_DHCP_FAILOVER: 847,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_DHCPV6_CLIENT: 546,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_DHCPV6_SERVER: 547,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_DICOM: 104,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_DISCARD: 9,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_DNSIX: 195,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_DOMAIN: 53,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_DSP: 33,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_ECHO: 7,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_EPP: 700,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_ESRO: 259,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_EXEC: 512,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_FINGER: 79,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_FTP: 21,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_FTP_DATA: 20,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_FTPS: 990,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_FTPS_DATA: 989,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_GODI: 848,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_GOPHER: 70,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_GTP_C: 2123,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_GTP_PRIME: 3386,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_GTP_U: 2152,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_HA_CLUSTER: 694,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_HOSTNAME: 101,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_HP_ALARM_MGR: 383,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_HTTP: 80,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_HTTP_ALT: 591,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_HTTP_MGMT: 280,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_HTTP_RPC: 593,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_HTTPS: 443,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_IEEE_MMS_SSL: 695,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_IMAP: 143,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_IMAP3: 220,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_IMAPS: 993,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_IPP: 631,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_IPSEC: 1293,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_IPX: 213,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_IRC: 194,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_IRIS_BEEP: 702,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_ISAKMP: 500,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_ISAKMP_NAT: 4500,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_ISCSI: 860,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_ISO_TSAP: 102,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_KERBEROS: 88,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_KERBEROS_ADM: 749,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_KLOGIN: 543,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_KPASSWD: 464,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_KSHELL: 544,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_L2TP: 1701,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_LDAP: 389,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_LDAPS: 636,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_LDP: 646,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_LMP: 701,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_LOGIN: 513,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_LPD: 515,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_LSP_PING: 3503,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_MAC_SERVER_ADM: 660,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_MATIP_A: 350,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_MATIP_B: 351,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_MICRO_BFD: 6784,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_MICROSOFT_DS: 445,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_MOBILE_IP: 434,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_MONITOR: 561,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_MPP: 218,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_MS_EXCHANGE: 691,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_MSDP: 639,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_MSP: 18,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_MSSQL_M: 1434,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_MSSQL_S: 1433,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_MULTIHOP_BFD: 4784,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_NAS: 991,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_NCP: 524,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_NETBIOS_DATA: 138,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_NETBIOS_NS: 137,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_NETBIOS_SS: 139,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_NETNEWS: 532,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_NETRJS_1: 71,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_NETRJS_2: 72,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_NETRJS_3: 73,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_NETRJS_4: 74,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_NETWALL: 533,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_NEW_RWHO: 550,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_NFS: 2049,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_NNTP: 119,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_NNTPS: 563,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_NTP: 123,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_ODMR: 366,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_OLSR: 698,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_OPENVPN: 1194,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_PIM_AUTO_RP: 496,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_PKIX_TIMESTAMP: 318,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_POP2: 109,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_POP3: 110,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_POP3S: 995,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_PPTP: 1723,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_PRINT_SRV: 170,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_PTP_EVENT: 319,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_PTP_GENERAL: 320,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_QMTP: 209,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_QOTD: 17,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_RADIUS: 1812,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_RADIUS_ACCT: 1813,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_REMOTE_MAIL: 50,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_REMOTEFS: 556,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_REMOTECMD: 641,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_RIP: 520,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_RJE: 5,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_RLP: 39,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_RLZDB: 635,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_RMC: 657,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_RMONITOR: 560,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_RPC2PORTMAP: 369,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_RSYNC: 873,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_RTELNET: 107,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_RTSP: 554,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_SGMP: 153,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_SILC: 706,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_SMUX: 199,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_SNA_GW: 108,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_SNMP: 161,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_SNMP_TRAP: 162,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_SNPP: 444,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_SMTP: 25,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_SQL_SVCS: 118,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_SQL: 156,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_SSH: 22,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_SUBMISSION: 587,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_SUNRPC: 111,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_SVCLOC: 427,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_SYSLOG: 514,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_SYSTAT: 11,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_TACACS: 49,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_TALK: 517,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_TCPMUX: 1,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_TCPNETHASPSRV: 475,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_TFTP: 69,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_TIME: 37,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_TIMED: 525,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_UPS: 401,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_XDMCP: 177,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_XNS_CH: 54,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_XNS_MAIL: 58,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_XNS_TIME: 52,
    api_filterscommon.ENUM_IPENTRYCOMMON_DESTINATION_PORT_NAME_Z3950: 210,
}

SROS_PROTOCOL_NAMES = {
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_AH: 51,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_ESP: 50,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_GGP: 3,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_ICMP6: 'ipv6-icmp',
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_IPV4: 'ip',
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_IPV6_DEST_OPTS: 'ipv6-opts',
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_IPV6_HOP: 0,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_MPLS_IN_IP: 137,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_NO_NEXT_HDR: 'ipv6-no-nxt',
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_OSPF: 'ospf-igp',
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_ROHC: 142,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_ST: 5
}

NXOS_PROTOCOL_NAMES = {
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_AH: 51,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_EGP: 8,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_EIGRP: 88,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_ESP: 50,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_GGP: 3,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_GRE: 47,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_ICMP: 1,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_ICMP6: 58,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_IDRP: 45,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_IGMP: 2,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_IGP: 9,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_IPV4: 4,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_IPV6: 41,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_IPV6_DEST_OPTS: 60,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_IPV6_HOP: 0,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_L2TP: 115,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_MPLS_IN_IP: 137,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_NO_NEXT_HDR: 59,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_OSPF: 89,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_PIM: 103,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_ROHC: 142,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_RSVP: 46,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_SCTP: 132,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_ST: 5,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_TCP: 6,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_UDP: 17,
    api_filterscommon.ENUM_IPENTRYCOMMON_PROTOCOL_NAME_VRRP: 112
}

SROS_TCP_FLAGS = {ENUM_TCPFLAGS_ACK, ENUM_TCPFLAGS_SYN, ENUM_TCPFLAGS_FIN,
                  ENUM_TCPFLAGS_RST, ENUM_TCPFLAGS_PSH, ENUM_TCPFLAGS_URG,
                  ENUM_TCPFLAG_ECE, ENUM_TCPFLAG_CWR, ENUM_TCPFLAG_NS}

NXOS_TCP_FLAGS = {ENUM_TCPFLAGS_ACK, ENUM_TCPFLAGS_SYN, ENUM_TCPFLAGS_FIN,
                  ENUM_TCPFLAGS_RST, ENUM_TCPFLAGS_PSH, ENUM_TCPFLAGS_URG,
                  ENUM_TCPFLAG_EST, ENUM_TCPFLAG_REV}

SROS_IPV4_ICMP_NAMES = {
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_DESTUNREACHABLE: 3,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_ECHO: 8,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_ECHOREQUEST: 8,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_ECHOREPLY: 0,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_PARAMPROBLEM: 12,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_REDIRECT: 5,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_ROUTERADVERTISE: 9,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_ROUTERSOLICIT: 10,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_SOURCEQUENCH: 4,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_TIMEEXCEEDED: 11,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_TIMESTAMP: 13,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_TIMESTAMPREPLY: 14
}

SROS_IPV6_ICMP_NAMES = {
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_DESTUNREACHABLE: 1,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_ECHOREPLY: 129,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_ECHO: 128,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_ECHOREQUEST: 128,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_MCASTRTRADV: 151,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_MCASTRTRSOLICIT: 152,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_MCASTRTRTERM: 153,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_MLDDONE: 132,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_MLDQUERY: 130,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_MLDREPORT: 131,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_MLDV2: 143,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_NEIGHBORADVERTISE: 136,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_NEIGHBORSOLICIT: 135,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_NODEINFOQUERY: 139,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_NODEINFORESPONSE: 140,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_PACKETTOOBIG: 2,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_PARAMPROBLEM: 4,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_REDIRECT: 137,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_ROUTERADVERTISE: 134,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_ROUTERRENUMBER: 138,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_ROUTERSOLICIT: 133,
    api_filterscommon.ENUM_IPENTRYCOMMON_ICMP_TYPE_NAME_TIMEEXCEEDED: 3
}

SROS_ETHER_TYPES = {
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_ARP: '0x806',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_AUTHENTICATION8021X: '0x88c7',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_ETHOAM: '0x8902',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_FCOE: '0x8906',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_FCOEINITIALIZATION: '0x8914',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_FLOWCONTROL: '0x8808',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_IPV4: '0x800',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_IPV6: '0x86dd',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_LACP: '0x8809',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_LLDP: '0x88cc',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_MACSEC: '0x88e5',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_MPLSMULTICAST: '0x8848',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_MPLSUNICAST: '0x8847',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_PBB: '0x88e7',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_PPPOEDISCOVERY: '0x8863',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_PPPOESESSION: '0x8864',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_PTP: '0x88f7',
    api_filterscommon.ENUM_MACENTRYCOMMON_ETHERTYPE_ROCE: '0x8915'
}

SROS_POLICER_SCOPE = {
    api_filterscommon.ENUM_RATELIMIT_SCOPE_GLOBAL: 'system',
    api_filterscommon.ENUM_RATELIMIT_SCOPE_SUBINTERFACE: 'filter'
}

SROS_DSCP_VALUE = ["be", "cp1", "cp2", "cp3", "cp4", "cp5", "cp6", "cp7",
                   "cs1", "cp9", "af11", "cp11", "af12", "cp13", "af13", "cp15",
                   "cs2", "cp17", "af21", "cp19", "af22", "cp21", "af23", "cp23",
                   "cs3", "cp25", "af31", "cp27", "af32", "cp29", "af33", "cp31",
                   "cs4", "cp33", "af41", "cp35", "af42", "cp37", "af43", "cp39",
                   "cs5", "cp41", "cp42", "cp43", "cp44", "cp45", "ef", "cp47",
                   "nc1", "cp49", "cp50", "cp51", "cp52", "cp53", "cp54", "cp55",
                   "nc2", "cp57", "cp58", "cp59", "cp60", "cp61", "cp62", "cp63"]


class SrlFilterQosBase:
    def set_destination_port_number(self, destinationPortNumber, destinationPortOperator, cfg):
        if destinationPortNumber is not None:
            cfg['destination-port'] = {'value': destinationPortNumber, 'operator': SRL_OPERATORS[destinationPortOperator]}

    def set_destination_port_name(self, destinationPortName, destinationPortOperator, cfg):
        if destinationPortName is not None:
            cfg['destination-port'] = {'value': destinationPortName.lower(), 'operator': SRL_OPERATORS[destinationPortOperator]}

    def set_destination_port_range(self, destinationPortRange, cfg):
        if destinationPortRange is not None:
            start_end = destinationPortRange.split('-', 1)
            cfg['destination-port'] = {'range': {'start': start_end[0], 'end': start_end[1]}}

    def set_source_port_number(self, sourcePortNumber, sourcePortOperator, cfg):
        if sourcePortNumber is not None:
            cfg['source-port'] = {'value': sourcePortNumber, 'operator': SRL_OPERATORS[sourcePortOperator]}

    def set_source_port_name(self, sourcePortName, sourcePortOperator, cfg):
        if sourcePortName is not None:
            cfg['source-port'] = {'value': sourcePortName.lower(), 'operator': SRL_OPERATORS[sourcePortOperator]}

    def set_source_port_range(self, sourcePortRange, cfg):
        if sourcePortRange is not None:
            start_end = sourcePortRange.split('-', 1)
            cfg['source-port'] = {'range': {'start': start_end[0], 'end': start_end[1]}}

    def set_ipv4_destination_prefix(self, destinationPrefix, cfg):
        if destinationPrefix is not None and iputils.is_ipv4(destinationPrefix.split('/')[0]) is True:
            cfg['destination-ip'] = {
                'prefix': destinationPrefix
            }

    def set_ipv4_source_prefix(self, sourcePrefix, cfg):
        if sourcePrefix is not None and iputils.is_ipv4(sourcePrefix.split('/')[0]) is True:
            cfg['source-ip'] = {
                'prefix': sourcePrefix
            }

    def set_ipv6_destination_prefix(self, destinationPrefix, cfg):
        if destinationPrefix is not None and iputils.is_ipv6(destinationPrefix.split('/')[0]) is True:
            v6_pfx = f"{iputils.compress_ipv6_address(destinationPrefix.split('/')[0])}/{destinationPrefix.split('/')[1]}"
            cfg['destination-ip'] = {
                'prefix': v6_pfx
            }

    def set_ipv6_source_prefix(self, sourcePrefix, cfg):
        if sourcePrefix is not None and iputils.is_ipv6(sourcePrefix.split('/')[0]) is True:
            v6_pfx = f"{iputils.compress_ipv6_address(sourcePrefix.split('/')[0])}/{sourcePrefix.split('/')[1]}"
            cfg['source-ip'] = {
                'prefix': v6_pfx
            }

    def set_fragment(self, fragment, firstFragment, cfg):
        if fragment is not None and fragment is True:
            cfg['fragment'] = fragment
            if firstFragment is not None:
                cfg['first-fragment'] = firstFragment

    def set_icmp_code(self, icmpCode, cfg):
        if icmpCode is not None:
            icmp = cfg.setdefault('icmp', {})
            icmp['code'] = icmpCode

    def set_icmp_type_number(self, icmpTypeNumber, cfg):
        if icmpTypeNumber is not None:
            icmp = cfg.setdefault('icmp', {})
            icmp['type'] = icmpTypeNumber

    def set_icmp_type_name(self, icmpTypeName, cfg):
        if icmpTypeName is not None and SRL_ICMP_NAMES[icmpTypeName] is not None:
            icmp = cfg.setdefault('icmp', {})
            icmp['type'] = SRL_ICMP_NAMES[icmpTypeName]

    def set_icmp6_code(self, icmpCode, cfg):
        if icmpCode is not None:
            icmp = cfg.setdefault('icmp6', {})
            icmp['code'] = icmpCode

    def set_icmp6_type_number(self, icmpTypeNumber, cfg):
        if icmpTypeNumber is not None:
            icmp = cfg.setdefault('icmp6', {})
            icmp['type'] = icmpTypeNumber

    def set_icmp6_type_name(self, icmpTypeName, cfg):
        if icmpTypeName is not None and SRL_ICMP6_NAMES[icmpTypeName] is not None:
            icmp = cfg.setdefault('icmp6', {})
            icmp['type'] = SRL_ICMP6_NAMES[icmpTypeName]

    def set_protocol_number(self, protocolNumber, cfg):
        if protocolNumber is not None:
            cfg['protocol'] = protocolNumber

    def set_protocol_name(self, protocolName, cfg):
        if protocolName is not None:
            cfg['protocol'] = protocolName.lower()

    def set_next_header_number(self, protocolNumber, cfg):
        if protocolNumber is not None:
            cfg['next-header'] = protocolNumber

    def set_next_header_name(self, protocolName, cfg):
        if protocolName is not None:
            cfg['next-header'] = protocolName.lower()

    def set_tcp_flags(self, tcpFlags, cfg):
        if tcpFlags is not None:
            cfg['tcp-flags'] = tcpFlags.lower()

    def set_ethertype(self, ethertype, cfg):
        if ethertype is not None:
            cfg['ethertype'] = SRL_ETHER_TYPES[ethertype]

    def set_destination_mac(self, destinationMAC, cfg):
        if destinationMAC is not None:
            dst_mac = cfg.setdefault('destination-mac', {})
            dst_mac['address'] = destinationMAC

    def set_destination_mac_mask(self, destinationMACMask, cfg):
        if destinationMACMask is not None:
            dst_mac = cfg.setdefault('destination-mac', {})
            dst_mac['mask'] = destinationMACMask

    def set_source_mac(self, sourceMAC, cfg):
        if sourceMAC is not None:
            src_mac = cfg.setdefault('source-mac', {})
            src_mac['address'] = sourceMAC

    def set_source_mac_mask(self, sourceMACMask, cfg):
        if sourceMACMask is not None:
            src_mac = cfg.setdefault('source-mac', {})
            src_mac['mask'] = sourceMACMask

    def set_outer_vlanid_value(self, outerVLANIDValue, outerVLANIDOperator, cfg):
        if outerVLANIDValue is not None:
            vlan = cfg.setdefault('vlan', {})
            out_vlan_id = vlan.setdefault('outermost-vlan-id', {})
            if outerVLANIDValue == 'none':
                out_vlan_id['none'] = '[null]'
            else:
                out_vlan_id['value'] = outerVLANIDValue
                if outerVLANIDOperator is not None:
                    out_vlan_id['operator'] = SRL_OPERATORS[outerVLANIDOperator]

    def set_outer_vlanid_range(self, outerVLANIDRange, cfg):
        if outerVLANIDRange is not None:
            vlan = cfg.setdefault('vlan', {})
            start_end = outerVLANIDRange.split('-', 1)
            vlan['outermost-vlan-id'] = {'range': {'start': start_end[0], 'end': start_end[1]}}

    def set_dscp(self, dscp, cfg):
        if dscp is not None:
            cfg['dscp-set'] = dscp

    def set_prefix_set(self, cfg, prefixSet: list[str], is_source, is_ipv4):
        if prefixSet is not None and len(prefixSet) > 0:
            src_dst_tag = 'source-ip' if is_source else 'destination-ip'
            prefixes = [{'name': pfx} for pfx in prefixSet]
            cfg[src_dst_tag] = {
                'prefix-list': prefixes,
            }


class SrosFilterQosBase:
    def _operator_numeric_val(self, number, operator):
        if operator == api_filterscommon.ENUM_IPENTRYCOMMON_SOURCE_PORT_OPERATOR_GREATEROREQUALS:
            return number - 1
        elif operator == api_filterscommon.ENUM_IPENTRYCOMMON_SOURCE_PORT_OPERATOR_LESSOREQUALS:
            return number + 1
        else:
            return number

    def set_destination_port_number(self, destinationPortNumber, destinationPortOperator, cfg):
        if destinationPortNumber is not None:
            cfg['dst-port'] = {SROS_OPERATORS[destinationPortOperator]: self._operator_numeric_val(number=destinationPortNumber, operator=destinationPortOperator)}

    def set_destination_port_name(self, destinationPortName, destinationPortOperator, cfg):
        if destinationPortName is not None:
            cfg['dst-port'] = {SROS_OPERATORS[destinationPortOperator]: self._operator_numeric_val(number=SROS_PORT_NAMES[destinationPortName], operator=destinationPortOperator)}

    def set_destination_port_range(self, destinationPortRange, cfg):
        if destinationPortRange is not None:
            start_end = destinationPortRange.split('-', 1)
            cfg['dst-port'] = {'range': {'start': start_end[0], 'end': start_end[1]}}

    def set_source_port_number(self, sourcePortNumber, sourcePortOperator, cfg):
        if sourcePortNumber is not None:
            cfg['src-port'] = {SROS_OPERATORS[sourcePortOperator]: self._operator_numeric_val(number=sourcePortNumber, operator=sourcePortOperator)}

    def set_source_port_name(self, sourcePortName, sourcePortOperator, cfg):
        if sourcePortName is not None:
            cfg['src-port'] = {SROS_OPERATORS[sourcePortOperator]: self._operator_numeric_val(number=SROS_PORT_NAMES[sourcePortName], operator=sourcePortOperator)}

    def set_source_port_range(self, sourcePortRange, cfg):
        if sourcePortRange is not None:
            start_end = sourcePortRange.split('-', 1)
            cfg['src-port'] = {'range': {'start': start_end[0], 'end': start_end[1]}}

    def set_ipv4_destination_prefix(self, destinationPrefix, cfg, prefix_lists, filter_name):
        if destinationPrefix is not None and iputils.is_ipv4(destinationPrefix.split('/')[0]) is True:
            pf_list = prefix_lists.get(destinationPrefix, None)
            if pf_list is None:
                num_of_pfx_list = len(prefix_lists)
                pfx_list_name = f'{filter_name}-plist-{num_of_pfx_list + 1}'
                pf_list = {
                    'prefix-list-name': pfx_list_name,
                    'prefix': [{'ip-prefix': destinationPrefix}]
                }
                prefix_lists[destinationPrefix] = pf_list

            cfg['dst-ip'] = {
                'ip-prefix-list': pf_list['prefix-list-name']
            }

    def set_ipv4_source_prefix(self, sourcePrefix, cfg, prefix_lists, filter_name):
        if sourcePrefix is not None and iputils.is_ipv4(sourcePrefix.split('/')[0]) is True:
            pf_list = prefix_lists.get(sourcePrefix, None)
            if pf_list is None:
                num_of_pfx_list = len(prefix_lists)
                pfx_list_name = f'{filter_name}-plist-{num_of_pfx_list + 1}'
                pf_list = {
                    'prefix-list-name': pfx_list_name,
                    'prefix': [{'ip-prefix': sourcePrefix}]
                }
                prefix_lists[sourcePrefix] = pf_list

            cfg['src-ip'] = {
                'ip-prefix-list': pf_list['prefix-list-name']
            }

    def set_fragment(self, fragment, firstFragment, cfg):
        if fragment is not None and fragment is True:
            cfg['fragment'] = 'true'
            if firstFragment is not None and firstFragment is True:
                cfg['fragment'] = 'first-only'

    def set_icmp_type_number(self, icmpTypeNumber, cfg):
        if icmpTypeNumber is not None:
            cfg['icmp'] = {
                'type': icmpTypeNumber
            }

    def set_ipv4_icmp_type_name(self, icmpTypeName, cfg):
        if icmpTypeName is not None:
            # convert name to number
            icmp = cfg.setdefault('icmp', {})
            icmp['type'] = SROS_IPV4_ICMP_NAMES[icmpTypeName]

    def set_ipv6_icmp_type_name(self, icmpTypeName, cfg):
        if icmpTypeName is not None:
            # convert name to number
            icmp = cfg.setdefault('icmp', {})
            icmp['type'] = SROS_IPV6_ICMP_NAMES[icmpTypeName]

    def set_protocol_number(self, protocolNumber, cfg):
        if protocolNumber is not None:
            cfg['protocol'] = protocolNumber

    def set_protocol_name(self, protocolName, cfg):
        if protocolName is not None:
            cfg['protocol'] = SROS_PROTOCOL_NAMES.get(protocolName, protocolName.lower())

    def set_tcp_flags(self, tcpFlags, cfg):
        if tcpFlags is not None:
            flags = tcpFlags.split("&")
            tcp_flags_cfg = cfg.setdefault('tcp-flags', {})
            for flag in flags:
                flag_value = True
                if flag.startswith('!'):
                    flag_value = False
                    flag = flag[1:]
                if flag not in SROS_TCP_FLAGS:
                    raise e.InvalidInput(f'tcpFlags for SROS is a logical expression using & and ! logical operators and the TCP flag names: {SROS_TCP_FLAGS}')
                tcp_flags_cfg[flag.lower()] = flag_value

    def set_icmp_code(self, icmpCode, cfg):
        if icmpCode is not None:
            icmp = cfg.setdefault('icmp', {})
            icmp['code'] = icmpCode

    def set_ipv6_destination_prefix(self, destinationPrefix, cfg, prefix_lists, filter_name):
        if destinationPrefix is not None and iputils.is_ipv6(destinationPrefix.split('/')[0]) is True:
            pf_list = prefix_lists.get(destinationPrefix, None)
            if pf_list is None:
                num_of_pfx_list = len(prefix_lists)
                pfx_list_name = f'{filter_name}-plist-{num_of_pfx_list + 1}'
                v6_pfx = f"{iputils.compress_ipv6_address(destinationPrefix.split('/')[0])}/{destinationPrefix.split('/')[1]}"
                pf_list = {
                    'prefix-list-name': pfx_list_name,
                    'prefix': [{'ipv6-prefix': v6_pfx}]
                }
                prefix_lists[destinationPrefix] = pf_list

            cfg['dst-ip'] = {
                'ipv6-prefix-list': pf_list['prefix-list-name']
            }

    def set_ipv6_source_prefix(self, sourcePrefix, cfg, prefix_lists, filter_name):
        if sourcePrefix is not None and iputils.is_ipv6(sourcePrefix.split('/')[0]) is True:
            pf_list = prefix_lists.get(sourcePrefix, None)
            if pf_list is None:
                num_of_pfx_list = len(prefix_lists)
                pfx_list_name = f'{filter_name}-plist-{num_of_pfx_list + 1}'
                v6_pfx = f"{iputils.compress_ipv6_address(sourcePrefix.split('/')[0])}/{sourcePrefix.split('/')[1]}"
                pf_list = {
                    'prefix-list-name': pfx_list_name,
                    'prefix': [{'ipv6-prefix': v6_pfx}]
                }
                prefix_lists[sourcePrefix] = pf_list

            cfg['src-ip'] = {
                'ipv6-prefix-list': pf_list['prefix-list-name']
            }

    def set_next_header_number(self, protocolNumber, cfg):
        if protocolNumber is not None:
            cfg['next-header'] = protocolNumber

    def set_next_header_name(self, protocolName, cfg):
        if protocolName is not None:
            cfg['next-header'] = SROS_PROTOCOL_NAMES.get(protocolName, protocolName.lower())

    def set_ethertype(self, ethertype, cfg):
        if ethertype:
            cfg['etype'] = SROS_ETHER_TYPES[ethertype]
            cfg['frame-type'] = 'ethernet-ii'

    def set_destination_mac(self, destinationMAC, cfg):
        if destinationMAC:
            dst_mac = cfg.setdefault('dst-mac', {})
            dst_mac['address'] = destinationMAC.lower()
            cfg['frame-type'] = 'ethernet-ii'

    def set_destination_mac_mask(self, destinationMACMask, cfg):
        if destinationMACMask:
            dst_mac = cfg.setdefault('dst-mac', {})
            dst_mac['mask'] = destinationMACMask.lower()
            cfg['frame-type'] = 'ethernet-ii'

    def set_source_mac(self, sourceMAC, cfg):
        if sourceMAC:
            src_mac = cfg.setdefault('src-mac', {})
            src_mac['address'] = sourceMAC.lower()
            cfg['frame-type'] = 'ethernet-ii'

    def set_source_mac_mask(self, sourceMACMask, cfg):
        if sourceMACMask:
            src_mac = cfg.setdefault('src-mac', {})
            src_mac['mask'] = sourceMACMask.lower()
            cfg['frame-type'] = 'ethernet-ii'

    def set_outer_vlanid_value(self, outerVLANIDValue, cfg, filter_cfg):
        if outerVLANIDValue:
            filter_cfg['type'] = 'vid'
            cfg.setdefault('outer-tag', {'tag': outerVLANIDValue})

    def set_outer_vlanid_range(self, outerVLANIDRange, cfg):
        if outerVLANIDRange:
            raise e.InvalidInput('outerVLANIDRange not supported on SROS platform')

    def set_outer_vlanid_operator(self, outerVLANIDOperator, cfg):
        if outerVLANIDOperator and outerVLANIDOperator != api_filterscommon.ENUM_MACENTRYCOMMON_OUTER_VLANID_OPERATOR_EQUALS:  # pragma: no cover
            raise e.InvalidInput("only outerVLANIDOperator [EQUALS] is supported on SROS platform")

    def set_dscp(self, dscp, cfg):
        if dscp is not None:
            cfg['dscp'] = SROS_DSCP_VALUE[dscp]

    def create_icmp_dscp_duplicates(self, entry, entry_cfg, entries):
        # get all combinations of icmp code and dscp values
        combinations = Utils.get_icmp_dscp_combinations(entry=entry)
        # print("Combinations to create: %s", combinations)
        # now create duplicates for each combination
        # do not duplcate for the first entry as it is already created
        is_first = True
        for comb in combinations:
            icmp, dscp = comb
            if icmp is None and dscp is None:
                return  # no dscp and icmp code to process
            if is_first:
                is_first = False
                if icmp is not None:
                    self.set_icmp_code(icmpCode=icmp, cfg=entry_cfg['match'])
                if dscp is not None:
                    self.set_dscp(dscp=dscp, cfg=entry_cfg['match'])
                continue
            entry_cp = json_deep_copy(entry_cfg)
            entry_cp['entry-id'] = Utils.generate_entry_id(entries=entries)
            if icmp is not None:
                self.set_icmp_code(icmpCode=icmp, cfg=entry_cp['match'])
            if dscp is not None:
                self.set_dscp(dscp=dscp, cfg=entry_cp['match'])
            entries.append(entry_cp)

    def set_prefix_set(self, cfg, prefixSet: list[str], is_source, is_ipv4):
        if prefixSet is not None and len(prefixSet) > 0:
            src_dst_tag = 'src-ip' if is_source else 'dst-ip'
            prefix_list_tag = 'ip-prefix-list' if is_ipv4 else 'ipv6-prefix-list'
            cfg[src_dst_tag] = {
                prefix_list_tag: prefixSet[0],
            }


class NxosFilterQosBase:
    def _operator_numeric_val(self, number, operator):
        if operator == api_filterscommon.ENUM_IPENTRYCOMMON_SOURCE_PORT_OPERATOR_GREATEROREQUALS:
            return number - 1
        elif operator == api_filterscommon.ENUM_IPENTRYCOMMON_SOURCE_PORT_OPERATOR_LESSOREQUALS:
            return number + 1
        else:
            return number

    def set_destination_port_number(self, destinationPortNumber, destinationPortOperator, cfg):
        if destinationPortNumber is not None:
            cfg['dstPortOp'] = SROS_OPERATORS[destinationPortOperator]
            cfg['dstPort1'] = self._operator_numeric_val(number=destinationPortNumber, operator=destinationPortOperator)

    def set_destination_port_name(self, destinationPortName, destinationPortOperator, cfg):
        if destinationPortName is not None:
            cfg['dstPortOp'] = SROS_OPERATORS[destinationPortOperator]
            cfg['dstPort1'] = self._operator_numeric_val(number=SROS_PORT_NAMES[destinationPortName], operator=destinationPortOperator)

    def set_destination_port_range(self, destinationPortRange, cfg):
        if destinationPortRange is not None:
            start_end = destinationPortRange.split('-', 1)
            cfg['dstPortOp'] = 'range'
            cfg['dstPort1'] = start_end[0]
            cfg['dstPort2'] = start_end[1]

    def set_source_port_number(self, sourcePortNumber, sourcePortOperator, cfg):
        if sourcePortNumber is not None:
            cfg['srcPortOp'] = SROS_OPERATORS[sourcePortOperator]
            cfg['srcPort1'] = self._operator_numeric_val(number=sourcePortNumber, operator=sourcePortOperator)

    def set_source_port_name(self, sourcePortName, sourcePortOperator, cfg):
        if sourcePortName is not None:
            cfg['srcPortOp'] = SROS_OPERATORS[sourcePortOperator]
            cfg['srcPort1'] = self._operator_numeric_val(number=SROS_PORT_NAMES[sourcePortName], operator=sourcePortOperator)

    def set_source_port_range(self, sourcePortRange, cfg):
        if sourcePortRange is not None:
            start_end = sourcePortRange.split('-', 1)
            cfg['srcPortOp'] = 'range'
            cfg['srcPort1'] = start_end[0]
            cfg['srcPort2'] = start_end[1]

    def set_ipv4_destination_prefix(self, destinationPrefix, cfg):
        if destinationPrefix is not None and iputils.is_ipv4(destinationPrefix.split('/')[0]) is True:
            parts = destinationPrefix.split('/')
            cfg['dstPrefix'] = parts[0]
            cfg['dstPrefixLength'] = parts[1] if len(parts) > 1 else 0
        else:
            cfg['dstPrefix'] = '0.0.0.0'

    def set_ipv4_source_prefix(self, sourcePrefix, cfg):
        if sourcePrefix is not None and iputils.is_ipv4(sourcePrefix.split('/')[0]) is True:
            parts = sourcePrefix.split('/')
            cfg['srcPrefix'] = parts[0]
            cfg['srcPrefixLength'] = parts[1] if len(parts) > 1 else 0
        else:
            cfg['srcPrefix'] = '0.0.0.0'

    def set_fragment(self, fragment, cfg):
        if fragment is not None and fragment is True:
            cfg['fragment'] = 'true'

    def set_icmp_type_number(self, icmpTypeNumber, cfg):
        if icmpTypeNumber is not None:
            cfg['icmpType'] = icmpTypeNumber

    def set_icmp_code(self, icmpCode, cfg):
        if icmpCode is not None:
            cfg['icmpCode'] = icmpCode[0]

    def set_ipv4_icmp_type_name(self, icmpTypeName, cfg):
        if icmpTypeName is not None:
            # convert name to number
            cfg['icmpType'] = SROS_IPV4_ICMP_NAMES[icmpTypeName]

    def set_ipv6_icmp_type_name(self, icmpTypeName, cfg):
        if icmpTypeName is not None:
            # convert name to number
            cfg['icmpType'] = SROS_IPV6_ICMP_NAMES[icmpTypeName]

    def set_protocol_number(self, protocolNumber, cfg):
        if protocolNumber is not None:
            cfg['protocol'] = protocolNumber

    def set_protocol_name(self, protocolName, cfg):
        if protocolName is not None:
            cfg['protocol'] = NXOS_PROTOCOL_NAMES.get(protocolName, 255)

    def set_tcp_flags(self, tcpFlags, cfg):
        if tcpFlags is not None:
            flags = tcpFlags.split("&")
            for flag in flags:
                if flag.startswith('!'):
                    continue
                if flag not in NXOS_TCP_FLAGS:
                    raise e.InvalidInput(f'tcpFlags for NXOS is a logical expression using & and ! logical operators and the TCP flag names: {NXOS_TCP_FLAGS}')
                cfg[flag.lower()] = True

    def set_ipv6_destination_prefix(self, destinationPrefix, cfg):
        if destinationPrefix is not None and iputils.is_ipv6(destinationPrefix.split('/')[0]) is True:
            parts = destinationPrefix.split('/')
            cfg['dstPrefix'] = parts[0]
            cfg['dstPrefixLength'] = parts[1] if len(parts) > 1 else 0
        else:
            cfg['dstPrefix'] = '0::0'

    def set_ipv6_source_prefix(self, sourcePrefix, cfg):
        if sourcePrefix is not None and iputils.is_ipv6(sourcePrefix.split('/')[0]) is True:
            parts = sourcePrefix.split('/')
            cfg['srcPrefix'] = parts[0]
            cfg['srcPrefixLength'] = parts[1] if len(parts) > 1 else 0
        else:
            cfg['srcPrefix'] = '0::0'

    def set_ethertype(self, ethertype, cfg):
        if ethertype:
            cfg['protocol'] = int(SROS_ETHER_TYPES[ethertype], 16)

    def set_destination_mac(self, destinationMAC, cfg):
        if destinationMAC:
            cfg['dstPrefix'] = destinationMAC.upper()

    def set_destination_mac_mask(self, destinationMACMask, cfg):
        if destinationMACMask:
            cfg['dstPrefixMask'] = destinationMACMask.upper()

    def set_source_mac(self, sourceMAC, cfg):
        if sourceMAC:
            cfg['srcPrefix'] = sourceMAC.upper()

    def set_source_mac_mask(self, sourceMACMask, cfg):
        if sourceMACMask:
            cfg['srcPrefixMask'] = sourceMACMask.upper()

    def set_outer_vlanid_value(self, outerVLANIDValue, cfg, filter_cfg):
        if outerVLANIDValue:
            cfg['vlan'] = outerVLANIDValue

    def set_outer_vlanid_range(self, outerVLANIDRange, cfg):
        if outerVLANIDRange:
            raise e.InvalidInput('outerVLANIDRange not supported on SROS platform')

    def set_outer_vlanid_operator(self, outerVLANIDOperator, cfg):
        if outerVLANIDOperator and outerVLANIDOperator != api_filterscommon.ENUM_MACENTRYCOMMON_OUTER_VLANID_OPERATOR_EQUALS:  # pragma: no cover
            raise e.InvalidInput("only outerVLANIDOperator [EQUALS] is supported on SROS platform")


class EosFilterQosBase:
    def _operator_numeric_val(self, number, operator):
        if operator == api_filterscommon.ENUM_IPENTRYCOMMON_SOURCE_PORT_OPERATOR_GREATEROREQUALS:
            return number - 1
        elif operator == api_filterscommon.ENUM_IPENTRYCOMMON_SOURCE_PORT_OPERATOR_LESSOREQUALS:
            return number + 1
        else:
            return number

    def set_destination_port_number(self, destinationPortNumber, destinationPortOperator, cfg):
        if destinationPortNumber is not None:
            cfg['destination-port'] = self._operator_numeric_val(number=destinationPortNumber, operator=destinationPortOperator)

    def set_destination_port_name(self, destinationPortName, destinationPortOperator, cfg):
        if destinationPortName is not None:
            cfg['destination-port'] = self._operator_numeric_val(number=SROS_PORT_NAMES[destinationPortName], operator=destinationPortOperator)

    def set_destination_port_range(self, destinationPortRange, cfg):
        if destinationPortRange is not None:
            start_end = destinationPortRange.split('-', 1)
            cfg['destination-port'] = f'{start_end[0]}..{start_end[1]}'

    def set_source_port_number(self, sourcePortNumber, sourcePortOperator, cfg):
        if sourcePortNumber is not None:
            cfg['source-port'] = self._operator_numeric_val(number=sourcePortNumber, operator=sourcePortOperator)

    def set_source_port_name(self, sourcePortName, sourcePortOperator, cfg):
        if sourcePortName is not None:
            cfg['source-port'] = self._operator_numeric_val(number=SROS_PORT_NAMES[sourcePortName], operator=sourcePortOperator)

    def set_source_port_range(self, sourcePortRange, cfg):
        if sourcePortRange is not None:
            start_end = sourcePortRange.split('-', 1)
            cfg['source-port'] = f'{start_end[0]}..{start_end[1]}'

    def set_ipv4_destination_prefix(self, destinationPrefix, cfg):
        if destinationPrefix is not None and iputils.is_ipv4(destinationPrefix.split('/')[0]) is True:
            cfg['destination-address'] = destinationPrefix
        # else:
        #     cfg['destination-address'] = '0.0.0.0/0'

    def set_ipv4_source_prefix(self, sourcePrefix, cfg):
        if sourcePrefix is not None and iputils.is_ipv4(sourcePrefix.split('/')[0]) is True:
            cfg['source-address'] = sourcePrefix
        # else:
        #     cfg['source-address'] = '0.0.0.0/0'

    # can not configure via gnmi
    def set_fragment(self, fragment, cfg):
        pass
        # if fragment is not None and fragment is True:
        #     cfg['fragment'] = 'true'

    def set_icmp_type_number(self, icmpTypeNumber, cfg):
        if icmpTypeNumber is not None:
            raise e.InvalidInput('icmp config set is not supported on EOS platform using gnmi')

    def set_icmp_code(self, icmpCode, cfg):
        if icmpCode is not None:
            raise e.InvalidInput('icmp config set is not supported on EOS platform using gnmi')

    def set_ipv4_icmp_type_name(self, icmpTypeName, cfg):
        if icmpTypeName is not None:
            raise e.InvalidInput('icmp config set is not supported on EOS platform using gnmi')

    def set_ipv6_icmp_type_name(self, icmpTypeName, cfg):
        if icmpTypeName is not None:
            raise e.InvalidInput('icmp config set is not supported on EOS platform using gnmi')

    def set_protocol_number(self, protocolNumber, cfg):
        if protocolNumber is not None:
            cfg['protocol'] = protocolNumber

    def set_protocol_name(self, protocolName, cfg):
        if protocolName is not None:
            cfg['protocol'] = NXOS_PROTOCOL_NAMES.get(protocolName, 255)

    def set_tcp_flags(self, tcpFlags, cfg):
        if tcpFlags is not None:
            flags = tcpFlags.split("&")
            exp_tcp_flags = cfg.setdefault('explicit-tcp-flags', [])
            for flag in flags:
                if flag.startswith('!'):
                    continue
                if flag not in NXOS_TCP_FLAGS:
                    raise e.InvalidInput(f'tcpFlags for NXOS is a logical expression using & and ! logical operators and the TCP flag names: {NXOS_TCP_FLAGS}')
                exp_tcp_flags.append(f'TCP_{flag}')

    def set_ipv6_destination_prefix(self, destinationPrefix, cfg):
        if destinationPrefix is not None and iputils.is_ipv6(destinationPrefix.split('/')[0]) is True:
            cfg['destination-address'] = destinationPrefix
        # else:
        #     cfg['destination-address'] = '::/0'

    def set_ipv6_source_prefix(self, sourcePrefix, cfg):
        if sourcePrefix is not None and iputils.is_ipv6(sourcePrefix.split('/')[0]) is True:
            cfg['source-address'] = sourcePrefix
        # else:
        #     cfg['source-address'] = '::/0'

    def set_ethertype(self, ethertype, cfg):
        if ethertype:
            cfg['ethertype'] = int(SROS_ETHER_TYPES[ethertype], 16)

    def set_destination_mac(self, destinationMAC, cfg):
        if destinationMAC:
            cfg['destination-mac'] = destinationMAC.lower()

    def set_destination_mac_mask(self, destinationMACMask, cfg):
        if destinationMACMask:
            cfg['destination-mac-mask'] = destinationMACMask.lower()

    def set_source_mac(self, sourceMAC, cfg):
        if sourceMAC:
            cfg['source-mac'] = sourceMAC.lower()

    def set_source_mac_mask(self, sourceMACMask, cfg):
        if sourceMACMask:
            cfg['source-mac-mask'] = sourceMACMask.lower()

    def set_outer_vlanid_value(self, outerVLANIDValue, cfg, filter_cfg):
        if outerVLANIDValue:
            raise e.InvalidInput('outerVLANIDValue not supported on EOS platform')

    def set_outer_vlanid_range(self, outerVLANIDRange, cfg):
        if outerVLANIDRange:
            raise e.InvalidInput('outerVLANIDRange not supported on EOS platform')

    def set_outer_vlanid_operator(self, outerVLANIDOperator, cfg):
        if outerVLANIDOperator and outerVLANIDOperator != api_filterscommon.ENUM_MACENTRYCOMMON_OUTER_VLANID_OPERATOR_EQUALS:  # pragma: no cover
            raise e.InvalidInput("outerVLANIDOperator is supported on EOS platform")


class Utils:
    @staticmethod
    def has_ipv4_config(entry):
        if entry is not None:
            if (entry.destination_port_number is not None
                or entry.destination_port_name is not None
                or entry.destination_port_range is not None
                or entry.source_port_number is not None
                or entry.source_port_name is not None
                or entry.source_port_range is not None
                or entry.fragment is True
                or entry.icmp_codes is not None
                or entry.icmp_type_number is not None
                or entry.protocol_number is not None
                or entry.protocol_name is not None
                    or entry.tcp_flags is not None):
                return True
            if entry.destination_prefix is not None:
                if iputils.is_ipv4(entry.destination_prefix.split('/')[0]) is True:
                    return True
            if entry.source_prefix is not None:
                if iputils.is_ipv4(entry.source_prefix.split('/')[0]) is True:
                    return True
            if Utils.has_ipv4_prefixType(entry)[0] is True:
                return True
            if entry.icmp_type_name is not None and entry.icmp_type_name in IPV4_ONLY_ICMP_NAMES:
                return True
        return False

    @staticmethod
    def has_ipv6_config(entry: api_filter.IPEntry | None) -> bool:
        if entry is not None:
            if (entry.destination_port_number is not None
                or entry.destination_port_name is not None
                or entry.destination_port_range is not None
                or entry.source_port_number is not None
                or entry.source_port_name is not None
                or entry.source_port_range is not None
                or entry.icmp_codes is not None
                or entry.icmp_type_number is not None
                or entry.protocol_number is not None
                or entry.protocol_name is not None
                    or entry.tcp_flags is not None):
                return True
            if entry.destination_prefix is not None:
                if iputils.is_ipv6(entry.destination_prefix.split('/')[0]) is True:
                    return True
            if entry.source_prefix is not None:
                if iputils.is_ipv6(entry.source_prefix.split('/')[0]) is True:
                    return True
            if Utils.has_ipv6_prefixType(entry)[0] is True:
                return True
            if entry.icmp_type_name is not None and entry.icmp_type_name in IPV6_ONLY_ICMP_NAMES:
                return True
        return False

    @staticmethod
    def has_ipv4_specific_config(entry: api_filter.IPEntry | None) -> bool:
        if entry is not None:
            if entry.fragment is not None and entry.fragment is True:
                return True

            if entry.destination_prefix is not None:
                if iputils.is_ipv4(entry.destination_prefix.split('/')[0]) is True:
                    return True

            if entry.source_prefix is not None:
                if iputils.is_ipv4(entry.source_prefix.split('/')[0]) is True:
                    return True

            if entry.icmp_type_name is not None and entry.icmp_type_name in IPV4_ONLY_ICMP_NAMES:
                return True

            if entry.protocol_name is not None and entry.protocol_name in IPV4_ONLY_PROTOCOL_NAMES:
                return True

            if Utils.has_ipv4_prefixType(entry)[0] is True:
                return True

        return False

    @staticmethod
    def has_ipv6_specific_config(entry: api_filter.IPEntry | None) -> bool:
        if entry is not None:
            if entry.destination_prefix is not None:
                if iputils.is_ipv6(entry.destination_prefix.split('/')[0]) is True:
                    return True

            if entry.source_prefix is not None:
                if iputils.is_ipv6(entry.source_prefix.split('/')[0]) is True:
                    return True

            if entry.icmp_type_name is not None and entry.icmp_type_name in IPV6_ONLY_ICMP_NAMES:
                return True

            if entry.protocol_name is not None and entry.protocol_name in IPV6_ONLY_PROTOCOL_NAMES:
                return True

            if Utils.has_ipv6_prefixType(entry)[0] is True:
                return True

        return False

    @staticmethod
    def has_ipv4_prefixType(entry: api_filter.IPEntry | None) -> tuple[bool, str | None]:
        if entry is not None:
            if hasattr(entry, 'source_prefix_sets') and entry.source_prefix_sets is not None:
                pfx_type = Utils.get_prefixSet_type(entry.source_prefix_sets)
                if pfx_type is api_filter.ENUM_ENTRY_TYPE_IPV4:
                    return True, api_filter.constants.Y_SOURCEPREFIXSETS
            if hasattr(entry, 'destination_prefix_sets') and entry.destination_prefix_sets is not None:
                pfx_type = Utils.get_prefixSet_type(entry.destination_prefix_sets)
                if pfx_type is api_filter.ENUM_ENTRY_TYPE_IPV4:
                    return True, api_filter.constants.Y_DESTINATIONPREFIXSETS
        return False, None

    @staticmethod
    def has_ipv6_prefixType(entry: api_filter.IPEntry | None) -> tuple[bool, str | None]:
        if entry is not None:
            if hasattr(entry, 'source_prefix_sets') and entry.source_prefix_sets is not None:
                pfx_type = Utils.get_prefixSet_type(entry.source_prefix_sets)
                if pfx_type is api_filter.ENUM_ENTRY_TYPE_IPV6:
                    return True, api_filter.constants.Y_SOURCEPREFIXSETS
            if hasattr(entry, 'destination_prefix_sets') and entry.destination_prefix_sets is not None:
                pfx_type = Utils.get_prefixSet_type(entry.destination_prefix_sets)
                if pfx_type is api_filter.ENUM_ENTRY_TYPE_IPV6:
                    return True, api_filter.constants.Y_DESTINATIONPREFIXSETS
        return False, None

    @staticmethod
    def get_prefixSet_type(prefixSetList: list[str]) -> str | None:
        for prefixSetName in prefixSetList:
            pfxset_cr = ecfg.get_cr(schema=api_ps.PREFIXSET_SCHEMA, name=prefixSetName)
            if not pfxset_cr:  # pragma: no cover
                raise e.MissingDependency('PrefixSet', prefixSetName)
            cr_obj = api_ps.PrefixSet.from_input(pfxset_cr)
            if cr_obj is not None:
                if cr_obj.spec.prefixes is not None and len(cr_obj.spec.prefixes) > 0:
                    first_prefix = cr_obj.spec.prefixes[0].prefix
                    if iputils.is_ipv4(first_prefix.split('/')[0]) is True:
                        return api_filter.ENUM_ENTRY_TYPE_IPV4
                    else:  # ipv6
                        return api_filter.ENUM_ENTRY_TYPE_IPV6
        return None

    @staticmethod
    def get_error_str_for_ip_entry(entry, type):
        if entry is not None:
            if type == api_filter.ENUM_ENTRY_TYPE_IPV4:
                if entry.destination_prefix is not None:
                    if iputils.is_ipv6(entry.destination_prefix.split('/')[0]) is True:
                        return "invalid destinationPrefix for IPV4 entry"

                if entry.source_prefix is not None:
                    if iputils.is_ipv6(entry.source_prefix.split('/')[0]) is True:
                        return "invalid sourcePrefix for IPV4 entry"

                if entry.icmp_type_name is not None and entry.icmp_type_name in IPV6_ONLY_ICMP_NAMES:
                    return "invalid icmpTypeName for IPV4 entry"

                if entry.protocol_name is not None and entry.protocol_name in IPV6_ONLY_PROTOCOL_NAMES:
                    return "invalid protocolName for IPV4 entry"

                isv6, attr = Utils.has_ipv6_prefixType(entry)
                if isv6 is True:
                    return f"invalid {attr} for IPV4 entry"

            elif type == api_filter.ENUM_ENTRY_TYPE_IPV6:
                if entry.fragment is not None and entry.fragment is True:
                    return "fragment can not be set to true for IPV6 entry"

                if entry.destination_prefix is not None:
                    if iputils.is_ipv4(entry.destination_prefix.split('/')[0]) is True:
                        return "invalid destinationPrefix for IPV6 entry"

                if entry.source_prefix is not None:
                    if iputils.is_ipv4(entry.source_prefix.split('/')[0]) is True:
                        return "invalid sourcePrefix for IPV6 entry"

                if entry.icmp_type_name is not None and entry.icmp_type_name in IPV4_ONLY_ICMP_NAMES:
                    return "invalid icmpTypeName for IPV6 entry"

                if entry.protocol_name is not None and entry.protocol_name in IPV4_ONLY_PROTOCOL_NAMES:
                    return "invalid protocolName for IPV6 entry"

                isv4, attr = Utils.has_ipv4_prefixType(entry)
                if isv4 is True:
                    return f"invalid {attr} for IPV6 entry"

        return None

    @staticmethod
    def generate_entry_id(entries: list):
        return (len(entries) + 1) * 5

    @staticmethod
    def generate_policer_id(entries: list):
        return len(entries) + 1

    @staticmethod
    def get_icmp_dscp_combinations(entry):
        # creeate list of tuple with all combinations, list is empty then add None
        # dscp = [10,20,30] and icmp code = [3,4]
        # [(10,3), (10,4), (20,3), (20,4), (30,3), (30,4)]
        # dscp = [None] and icmp code = [3,4]
        # [(None,3), (None,4)]
        # dscp = [10,20,30] and icmp code = [None]
        # [(10,None), (20,None), (30,None)]
        # dscp = [None] and icmp code = [None]
        # [(None,None)]
        combinations = []
        if entry.ip_entry and entry.ip_entry.icmp_codes and len(entry.ip_entry.icmp_codes) > 0:
            icmp_codes = entry.ip_entry.icmp_codes
        else:
            icmp_codes = [None]
        if entry.ip_entry and entry.ip_entry.dscp_values and len(entry.ip_entry.dscp_values) > 0:
            dscp_values = entry.ip_entry.dscp_values
        else:
            dscp_values = [None]
        for icmp in icmp_codes:
            for dscp in dscp_values:
                combinations.append((icmp, dscp))
        return combinations
