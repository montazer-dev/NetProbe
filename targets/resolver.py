"""DNS resolution utilities."""
import socket
import sys
from typing import List, Tuple

def resolve_target(target: str) -> str:
    try:
        socket.inet_aton(target)
        return target
    except OSError:
        pass
    try:
        return socket.gethostbyname(target)
    except socket.gaierror:
        print(f"[ERROR] Could not resolve hostname: {target}")
        sys.exit(1)

def resolve_targets(targets: List[str]) -> List[Tuple[str, str]]:
    resolved = []
    for target in targets:
        try:
            ip = resolve_target(target)
            resolved.append((target, ip))
        except SystemExit:
            pass
    return resolved
