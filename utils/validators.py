"""Input validation utilities."""
import re


def is_valid_ip(ip: str) -> bool:
    pattern = r"^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})$"
    match = re.match(pattern, ip)
    if not match:
        return False
    return all(0 <= int(octet) <= 255 for octet in match.groups())

def is_valid_hostname(hostname: str) -> bool:
    if not hostname or len(hostname) > 255:
        return False
    label_pattern = re.compile(r"^[a-zA-Z0-9]([a-zA-Z0-9-]*[a-zA-Z0-9])?$")
    labels = hostname.split(".")
    return all(
        label and len(label) <= 63 and label_pattern.match(label)
        for label in labels
    )

def validate_port(port: int) -> bool:
    return 1 <= port <= 65535

def validate_target(target: str) -> str:
    if is_valid_ip(target):
        return "ip"
    if is_valid_hostname(target):
        return "hostname"
    return "invalid"
