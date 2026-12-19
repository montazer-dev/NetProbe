import asyncio
import socket
import time

from core.scanner_factory import scan_ports
from core.tcp_scanner import _grab_banner
from ports.services import get_service_name


def _free_tcp_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


async def _accept_and_close(reader, writer):
    try:
        writer.close()
        await writer.wait_closed()
    except OSError:
        pass


def test_scan_tcp_finds_open_port_and_skips_closed_port(capsys):
    async def banner_server(reader, writer):
        try:
            writer.write(b"SSH-2.0-TestBanner\r\n")
            await writer.drain()
            try:
                await asyncio.wait_for(reader.read(64), timeout=0.2)
            except (asyncio.TimeoutError, OSError):
                pass
        except OSError:
            pass
        finally:
            try:
                writer.close()
                await writer.wait_closed()
            except OSError:
                pass

    async def scenario():
        server = await asyncio.start_server(banner_server, "127.0.0.1", 0)
        open_port = server.sockets[0].getsockname()[1]
        closed_port = _free_tcp_port()
        async with server:
            without_banner = await scan_ports(
                "127.0.0.1",
                [closed_port, open_port],
                protocol="tcp",
                timeout=0.5,
                concurrency=10,
                banner=False,
                quiet=True,
            )
            with_banner = await scan_ports(
                "127.0.0.1",
                [closed_port, open_port],
                protocol="tcp",
                timeout=0.5,
                concurrency=10,
                banner=True,
                quiet=True,
            )
        return open_port, closed_port, without_banner, with_banner

    open_port, closed_port, without_banner, with_banner = asyncio.run(scenario())
    capsys.readouterr()

    expected_service = get_service_name(open_port, "tcp")
    assert without_banner == [(open_port, expected_service, "")]
    assert with_banner == [(open_port, expected_service, "SSH-2.0-TestBanner")]
    assert all(port != closed_port for port, _, _ in with_banner)


def test_scan_factory_accepts_uppercase_protocol(capsys):
    async def scenario():
        server = await asyncio.start_server(_accept_and_close, "127.0.0.1", 0)
        port = server.sockets[0].getsockname()[1]
        async with server:
            results = await scan_ports(
                "127.0.0.1",
                [port],
                protocol="TCP",
                timeout=0.5,
                concurrency=5,
                quiet=True,
            )
            await asyncio.sleep(0.05)
        return port, results

    port, results = asyncio.run(scenario())
    capsys.readouterr()
    assert results == [(port, get_service_name(port, "tcp"), "")]


def test_grab_banner_truncates_to_200_characters(capsys):
    async def long_banner_server(reader, writer):
        try:
            writer.write(b"A" * 300)
            await writer.drain()
        except OSError:
            pass
        finally:
            try:
                writer.close()
                await writer.wait_closed()
            except OSError:
                pass

    async def scenario():
        server = await asyncio.start_server(long_banner_server, "127.0.0.1", 0)
        port = server.sockets[0].getsockname()[1]
        async with server:
            banner = await _grab_banner("127.0.0.1", port, 1.0)
            await asyncio.sleep(0.05)
        return banner

    banner = asyncio.run(scenario())
    assert len(banner) == 200
    assert set(banner) == {"A"}


def test_grab_banner_returns_empty_string_for_closed_port():
    port = _free_tcp_port()
    assert asyncio.run(_grab_banner("127.0.0.1", port, 0.3)) == ""


def test_scan_tcp_quiet_suppresses_per_port_output(capsys):
    async def scenario():
        server = await asyncio.start_server(_accept_and_close, "127.0.0.1", 0)
        port = server.sockets[0].getsockname()[1]
        async with server:
            results = await scan_ports(
                "127.0.0.1",
                [port],
                protocol="tcp",
                timeout=0.5,
                concurrency=5,
                quiet=True,
            )
            await asyncio.sleep(0.05)
        return port, results

    asyncio.run(scenario())
    captured = capsys.readouterr().out
    assert captured == ""


def test_grab_banner_strips_escape_sequences_and_controls(capsys):
    async def evil_banner_server(reader, writer):
        try:
            await asyncio.wait_for(reader.read(16), timeout=0.5)
            writer.write(b"\x1b[31mSSH-2.0-Evil\x1b[0m\x07\x00\r\n")
            await writer.drain()
        except (asyncio.TimeoutError, OSError):
            pass
        finally:
            try:
                writer.close()
                await writer.wait_closed()
            except OSError:
                pass

    async def scenario():
        server = await asyncio.start_server(evil_banner_server, "127.0.0.1", 0)
        port = server.sockets[0].getsockname()[1]
        async with server:
            banner = await _grab_banner("127.0.0.1", port, 1.0)
            await asyncio.sleep(0.05)
        return banner

    banner = asyncio.run(scenario())
    capsys.readouterr()
    assert banner == "SSH-2.0-Evil"


def test_grab_banner_uses_given_read_timeout(capsys):
    async def silent_server(reader, writer):
        try:
            await asyncio.wait_for(reader.read(16), timeout=3.0)
            await asyncio.sleep(2.0)
        except (asyncio.TimeoutError, OSError):
            pass
        finally:
            try:
                writer.close()
                await writer.wait_closed()
            except OSError:
                pass

    async def scenario():
        server = await asyncio.start_server(silent_server, "127.0.0.1", 0)
        port = server.sockets[0].getsockname()[1]
        async with server:
            started = time.monotonic()
            banner = await _grab_banner("127.0.0.1", port, 0.2)
            elapsed = time.monotonic() - started
        return banner, elapsed

    banner, elapsed = asyncio.run(scenario())
    capsys.readouterr()
    assert banner == ""
    assert elapsed < 1.5
