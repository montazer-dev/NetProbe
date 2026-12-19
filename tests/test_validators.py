import pytest

from utils.validators import is_valid_hostname, is_valid_ip, validate_port, validate_target


@pytest.mark.parametrize(
    "ip", ["0.0.0.0", "127.0.0.1", "192.168.1.1", "10.0.0.255", "255.255.255.255"]
)
def test_is_valid_ip_accepts_valid_addresses(ip):
    assert is_valid_ip(ip)


@pytest.mark.parametrize(
    "ip", ["", "256.1.1.1", "1.2.3", "1.2.3.4.5", "a.b.c.d", "1.2.3.-1", " 127.0.0.1"]
)
def test_is_valid_ip_rejects_invalid_addresses(ip):
    assert not is_valid_ip(ip)


@pytest.mark.parametrize(
    "hostname",
    ["example.com", "localhost", "sub-domain.example.co.uk", "a1.b2", "scanme.nmap.org"],
)
def test_is_valid_hostname_accepts_valid_names(hostname):
    assert is_valid_hostname(hostname)


@pytest.mark.parametrize(
    "hostname",
    ["", "-example.com", "example-.com", "exa mple.com", "bad_host.com", "a" * 256],
)
def test_is_valid_hostname_rejects_invalid_names(hostname):
    assert not is_valid_hostname(hostname)


def test_validate_port_boundaries():
    assert validate_port(1)
    assert validate_port(65535)
    assert not validate_port(0)
    assert not validate_port(65536)


def test_validate_target_classifies_input():
    assert validate_target("8.8.8.8") == "ip"
    assert validate_target("example.com") == "hostname"
    assert validate_target("not a host!") == "invalid"
    assert validate_target("") == "invalid"
