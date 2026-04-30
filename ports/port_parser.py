"""Parse port range specifications."""
import sys
from typing import List

def validate_port(port: int) -> bool:
    return 1 <= port <= 65535

def parse_ports_arg(ports_str: str) -> List[int]:
    ports_set = set()
    for part in ports_str.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            try:
                start, end = part.split("-", 1)
                start, end = int(start.strip()), int(end.strip())
                if not validate_port(start) or not validate_port(end) or start > end:
                    print(f"[ERROR] Invalid port range: {part}")
                    sys.exit(1)
                ports_set.update(range(start, end + 1))
            except ValueError:
                print(f"[ERROR] Invalid port range: {part}")
                sys.exit(1)
        else:
            try:
                p = int(part)
                if not validate_port(p):
                    print(f"[ERROR] Port out of range (1-65535): {p}")
                    sys.exit(1)
                ports_set.add(p)
            except ValueError:
                print(f"[ERROR] Invalid port: {part}")
                sys.exit(1)
    if not ports_set:
        print("[ERROR] No valid ports specified.")
        sys.exit(1)
    return sorted(ports_set)
