import asyncio
from typing import List, Tuple
from .tcp_scanner import scan_tcp
from .udp_scanner import scan_udp


async def scan_ports(
    ip: str,
    ports: List[int],
    protocol: str = "tcp",
    timeout: float = 0.3,
    concurrency: int = 500,
    banner: bool = False,
    quiet: bool = False,
) -> List[Tuple[int, str, str]]:
    """
    Scan ports on a target IP using the specified protocol.

    Args:
        ip: Target IP address.
        ports: List of port numbers to scan.
        protocol: 'tcp' or 'udp'.
        timeout: Connection timeout per port in seconds.
        concurrency: Maximum concurrent connections.
        banner: If True, attempt banner grabbing on open ports (TCP only).
        quiet: If True, suppress per-port console output.

    Returns:
        List of (port, service_name, banner_or_status) tuples for open ports.
    """
    if protocol.lower() == "udp":
        return await scan_udp(ip, ports, timeout, concurrency, quiet)
    else:
        return await scan_tcp(ip, ports, timeout, concurrency, banner, quiet)