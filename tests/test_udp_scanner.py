import asyncio
import socket

from core.scanner_factory import scan_ports
from core.udp_scanner import UDP_PROBES
from ports.services import get_service_name


class EchoProtocol(asyncio.DatagramProtocol):
    def connection_made(self, transport):
        self.transport = transport

    def datagram_received(self, data, addr):
        self.transport.sendto(b"echo:" + data, addr)


def _free_udp_port():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def test_builtin_udp_probes_cover_expected_services():
    assert set(UDP_PROBES) == {53, 123, 161, 1900}
    assert all(isinstance(payload, (bytes, bytearray)) and payload for payload in UDP_PROBES.values())


def test_udp_scan_reports_responding_port_as_open(capsys):
    async def scenario():
        loop = asyncio.get_running_loop()
        transport, _ = await loop.create_datagram_endpoint(
            EchoProtocol, local_addr=("127.0.0.1", 0)
        )
        port = transport.get_extra_info("sockname")[1]
        try:
            results = await scan_ports(
                "127.0.0.1",
                [port],
                protocol="udp",
                timeout=0.5,
                concurrency=5,
                quiet=True,
            )
        finally:
            transport.close()
        return port, results

    port, results = asyncio.run(scenario())
    capsys.readouterr()
    assert results == [(port, get_service_name(port, "udp"), "open")]


def test_udp_scan_marks_silent_port_as_open_filtered(capsys):
    async def scenario():
        blackhole = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        blackhole.bind(("127.0.0.1", 0))
        port = blackhole.getsockname()[1]
        try:
            results = await scan_ports(
                "127.0.0.1",
                [port],
                protocol="udp",
                timeout=0.2,
                concurrency=5,
                quiet=True,
            )
        finally:
            blackhole.close()
        return port, results

    port, results = asyncio.run(scenario())
    capsys.readouterr()
    assert results == [(port, get_service_name(port, "udp"), "open/filtered")]


def test_udp_scan_ignores_closed_port(capsys):
    port = _free_udp_port()

    results = asyncio.run(
        scan_ports(
            "127.0.0.1",
            [port],
            protocol="udp",
            timeout=0.3,
            concurrency=5,
            quiet=True,
        )
    )
    capsys.readouterr()
    assert results == []
