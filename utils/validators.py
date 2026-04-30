"""Input validation utilities."""
import re

def is_valid_ip(ip: str) -> bool:
    pattern = r"^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})$"
    match = re.match(pattern, ip)
    if not match:
        return False
    return all(0 <= int(octet) <= 255 for octet in match.groups())

def is_valid_hostname(hostname: str) -> bool:
    if len(hostname) > 255:
        return False
    allowed = re.compile(r"^[a-zA-Z0-9]([a-zA-Z0-9\-\.]*[a-zA-Z0-9])?$")
    return bool(allowed.match(hostname))

def validate_port(port: int) -> bool:
    return 1 <= port <= 65535

def validate_target(target: str) -> str:
    if is_valid_ip(target):
        return "ip"
    if is_valid_hostname(target):
        return "hostname"
    return "invalid"
