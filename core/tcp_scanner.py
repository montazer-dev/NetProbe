"""
Asynchronous TCP port scanner.
"""

import asyncio
import sys
from typing import List, Tuple
from ports.services import get_service_name
from utils.progress import ProgressTracker


async def _grab_banner(ip: str, port: int, timeout: float) -> str:
    """
    Attempt to grab a banner from an open TCP port.

    Sends a generic probe and waits briefly for a response.

    Args:
        ip: Target IP.
        port: Open port number.
        timeout: Read timeout.

    Returns:
        Banner string, or empty string if nothing received.
    """
    try:
        reader, writer = await asyncio.wait_for(
            asyncio.open_connection(ip, port),
            timeout=timeout
        )
        # Some services only send data after receiving a probe
        # Send a generic newline probe
        writer.write(b"\r\n")
        await writer.drain()
        try:
            data = await asyncio.wait_for(reader.read(1024), timeout=2.0)
            banner = data.decode("utf-8", errors="replace").strip()
        except asyncio.TimeoutError:
            banner = ""
        writer.close()
        await writer.wait_closed()
        return banner[:200]  # Truncate
    except Exception:
        return ""


async def _scan_single_tcp(ip: str, port: int, timeout: float) -> bool:
    """
    Check if a single TCP port is open.

    Args:
        ip: Target IP.
        port: Port number.
        timeout: Connection timeout.

    Returns:
        True if the port accepted the connection, False otherwise.
    """
    try:
        _, writer = await asyncio.wait_for(
            asyncio.open_connection(ip, port),
            timeout=timeout
        )
        writer.close()
        await writer.wait_closed()
        return True
    except (asyncio.TimeoutError, ConnectionRefusedError, OSError):
        return False
    except Exception:
        return False


async def scan_tcp(
    ip: str,
    ports: List[int],
    timeout: float = 0.3,
    concurrency: int = 500,
    banner: bool = False,
    quiet: bool = False,
) -> List[Tuple[int, str, str]]:
    """
    Scan TCP ports asynchronously with optional banner grabbing.

    Args:
        ip: Target IP address.
        ports: List of ports to scan.
        timeout: Connection timeout per port.
        concurrency: Max simultaneous connections.
        banner: Grab banners from open ports.
        quiet: Suppress real-time output.

    Returns:
        List of (port, service_name, banner_text) tuples for open ports.
    """
    open_ports = []
    progress = ProgressTracker(len(ports), "ports")
    semaphore = asyncio.Semaphore(concurrency)
    lock = asyncio.Lock()

    async def scan_one(port: int):
        async with semaphore:
            is_open = await _scan_single_tcp(ip, port, timeout)

        async with lock:
            if not quiet:
                progress.update()
            if is_open:
                service = get_service_name(port, "tcp")
                banner_text = ""
                if banner:
                    if not quiet:
                        sys.stdout.write(f"\n[*] Grabbing banner: port {port}...")
                        sys.stdout.flush()
                    banner_text = await _grab_banner(ip, port, timeout)
                open_ports.append((port, service, banner_text))
                if not quiet:
                    banner_suffix = f" - {banner_text[:80]}" if banner_text else ""
                    sys.stdout.write(f"\n[OPEN] Port {port} - {service}{banner_suffix}\n")
                    sys.stdout.flush()

    tasks = [scan_one(port) for port in ports]
    await asyncio.gather(*tasks)

    if not quiet:
        progress.finish()

    open_ports.sort(key=lambda x: x[0])
    return open_ports