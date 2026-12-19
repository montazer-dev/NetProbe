from ports.services import (
    TCP_SERVICES,
    UDP_SERVICES,
    get_common_ports,
    get_service_name,
)


def test_tcp_service_lookup():
    assert get_service_name(22) == "SSH"
    assert get_service_name(80, "tcp") == "HTTP"
    assert get_service_name(443, "TCP") == "HTTPS"
    assert get_service_name(5432, "tcp") == "PostgreSQL"
    assert get_service_name(99999) == "Unknown"


def test_udp_service_lookup_falls_back_to_tcp_then_unknown():
    assert get_service_name(53, "udp") == "DNS"
    assert get_service_name(1900, "UDP") == "UPnP"
    assert get_service_name(22, "udp") == "SSH"
    assert get_service_name(65000, "udp") == "Unknown"


def test_common_port_lists_are_sorted_and_unique():
    assert len(TCP_SERVICES) == 80
    assert len(UDP_SERVICES) == 12
    for protocol, table in (("tcp", TCP_SERVICES), ("udp", UDP_SERVICES)):
        ports = get_common_ports(protocol)
        assert ports == sorted(table)
        assert len(ports) == len(set(ports))
        assert all(1 <= port <= 65535 for port in ports)
