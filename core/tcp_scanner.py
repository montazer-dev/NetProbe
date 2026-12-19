"""Asynchronous TCP port scanner."""

import asyncio
import sys

from ports.services import get_service_name
from utils.progress import ProgressTracker
from utils.sanitize import sanitize_banner


async def _grab_banner(ip: str, port: int, timeout: float) -> str:
    """Grab a banner from an open TCP port, returning sanitized text (max 200 chars)."""
    writer = None
    try:
        reader, writer = await asyncio.wait_for(
            asyncio.open_connection(ip, port),
            timeout=timeout,
        )
        # Some services only send data after receiving a probe.
        writer.write(b"\r\n")
        await writer.drain()
        try:
            data = await asyncio.wait_for(reader.read(1024), timeout=timeout)
        except asyncio.TimeoutError:
            data = b""
        return sanitize_banner(data.decode("utf-8", errors="replace"), max_length=200)
    except (asyncio.TimeoutError, OSError):
        return ""
    finally:
        if writer is not None:
            try:
                writer.close()
                await writer.wait_closed()
            except OSError:
                pass


async def _scan_single_tcp(ip: str, port: int, timeout: float) -> bool:
    """Return True if a TCP connection to ip:port succeeds within timeout."""
    writer = None
    try:
        _, writer = await asyncio.wait_for(
            asyncio.open_connection(ip, port),
            timeout=timeout,
        )
        return True
    except (asyncio.TimeoutError, OSError):
        return False
    finally:
        if writer is not None:
            try:
                writer.close()
                await writer.wait_closed()
            except OSError:
                pass


async def scan_tcp(
    ip: str,
    ports: list[int],
    timeout: float = 0.3,
    concurrency: int = 500,
    banner: bool = False,
    quiet: bool = False,
) -> list[tuple[int, str, str]]:
    """Scan TCP ports asynchronously with optional banner grabbing.

    Returns a list of (port, service_name, banner_text) tuples for open ports.
    """
    open_ports: list[tuple[int, str, str]] = []
    progress = ProgressTracker(len(ports), "ports")
    semaphore = asyncio.Semaphore(concurrency)
    lock = asyncio.Lock()

    async def scan_one(port: int) -> None:
        async with semaphore:
            is_open = await _scan_single_tcp(ip, port, timeout)
            async with lock:
                if not quiet:
                    progress.update()
                if is_open and banner and not quiet:
                    sys.stdout.write(f"\n[*] Grabbing banner: port {port}...")
                    sys.stdout.flush()
            if not is_open:
                return

            banner_text = ""
            if banner:
                # Run the banner read outside the lock so slow banners do not
                # block progress updates or other open ports.
                banner_text = await _grab_banner(ip, port, timeout)

            service = get_service_name(port, "tcp")
            async with lock:
                open_ports.append((port, service, banner_text))
                if not quiet:
                    banner_suffix = f" - {banner_text[:80]}" if banner_text else ""
                    sys.stdout.write(f"\n[OPEN] Port {port} - {service}{banner_suffix}\n")
                    sys.stdout.flush()

    tasks = [scan_one(port) for port in ports]
    await asyncio.gather(*tasks)

    if not quiet:
        progress.finish()

    open_ports.sort(key=lambda item: item[0])
    return open_ports
