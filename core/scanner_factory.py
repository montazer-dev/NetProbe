from .tcp_scanner import scan_tcp
from .udp_scanner import scan_udp


async def scan_ports(
    ip: str,
    ports: list[int],
    protocol: str = "tcp",
    timeout: float = 0.3,
    concurrency: int = 500,
    banner: bool = False,
    quiet: bool = False,
) -> list[tuple[int, str, str]]:
    """Scan ports on a target IP using the specified protocol.

    Returns a list of (port, service_name, banner_or_status) tuples for open ports.
    """
    if protocol.lower() == "udp":
        return await scan_udp(ip, ports, timeout, concurrency, quiet)
    return await scan_tcp(ip, ports, timeout, concurrency, banner, quiet)
