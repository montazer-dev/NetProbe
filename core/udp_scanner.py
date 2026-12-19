"""Asynchronous UDP port scanner.

UDP scanning is fundamentally different from TCP: there's no handshake.
We send a datagram and analyze the response (or lack thereof).
An ICMP "port unreachable" means closed. No response means open|filtered.
"""

import asyncio
import socket
import sys

from ports.services import get_service_name
from utils.progress import ProgressTracker

# Common UDP probes that elicit responses from specific services
UDP_PROBES = {
    53: b"\x00\x00\x01\x00\x00\x01\x00\x00\x00\x00\x00\x00\x07version\x04bind\x00\x00\x10\x00\x03",
    161: b"\x30\x26\x02\x01\x01\x04\x06public\xa0\x19\x02\x01\x00\x02\x01\x00\x02\x01\x00\x30\x0e\x30\x0c\x06\x08\x2b\x06\x01\x02\x01\x01\x01\x00\x05\x00",
    123: b"\xe3\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00",
    1900: b"M-SEARCH * HTTP/1.1\r\nHOST: 239.255.255.250:1900\r\nMAN: \"ssdp:discover\"\r\nST: ssdp:all\r\nMX: 1\r\n\r\n",
}


async def _scan_single_udp(ip: str, port: int, timeout: float) -> str:
    """Probe a single UDP port and return its status."""
    loop = asyncio.get_running_loop()

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setblocking(False)

    try:
        sock.bind(("", 0))
        sock.connect((ip, port))

        probe = UDP_PROBES.get(port, b"\x00")
        await loop.sock_sendall(sock, probe)

        try:
            await asyncio.wait_for(loop.sock_recv(sock, 4096), timeout=timeout)
            return "open"
        except asyncio.TimeoutError:
            return "open|filtered"
        except OSError:
            return "closed"
    except ConnectionRefusedError:
        return "closed"
    except (OSError, asyncio.TimeoutError):
        return "error"
    finally:
        sock.close()


async def scan_udp(
    ip: str,
    ports: list[int],
    timeout: float = 1.0,
    concurrency: int = 200,
    quiet: bool = False,
) -> list[tuple[int, str, str]]:
    """Scan UDP ports asynchronously. Returns (port, service, status) for open ports."""
    open_ports: list[tuple[int, str, str]] = []
    progress = ProgressTracker(len(ports), "ports")
    semaphore = asyncio.Semaphore(concurrency)
    lock = asyncio.Lock()

    async def probe_one(port: int) -> None:
        async with semaphore:
            status = await _scan_single_udp(ip, port, timeout)

        async with lock:
            if not quiet:
                progress.update()
            if status in ("open", "open|filtered"):
                service = get_service_name(port, "udp")
                display_status = status.replace("|", "/")
                open_ports.append((port, service, display_status))
                if not quiet:
                    sys.stdout.write(f"\n[{display_status.upper()}] Port {port} - {service}\n")
                    sys.stdout.flush()

    tasks = [probe_one(port) for port in ports]
    await asyncio.gather(*tasks)

    if not quiet:
        progress.finish()

    open_ports.sort(key=lambda item: item[0])
    return open_ports
