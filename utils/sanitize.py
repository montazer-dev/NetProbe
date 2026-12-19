"""Text sanitization helpers for untrusted service data."""

import re

# CSI / OSC / two-byte ANSI escape sequences (colors, cursor movement, title changes).
_ANSI_ESCAPE = re.compile(
    r"\x1b(?:\[[0-?]*[ -/]*[@-~]|\][^\x07]*(?:\x07|\x1b\\)|[@-Z\\-_])"
)
# C0 controls except \n and \t, DEL, and C1 controls.
_CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]")
# Unicode bidirectional overrides that can visually spoof text.
_BIDI_CONTROLS = re.compile(r"[\u202a-\u202e\u2066-\u2069\u200e\u200f]")

_CSV_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def sanitize_text(value: str) -> str:
    """Remove terminal escape sequences and dangerous control characters."""
    text = str(value).replace("\r\n", "\n").replace("\r", "\n")
    text = _ANSI_ESCAPE.sub("", text)
    text = _CONTROL_CHARS.sub("", text)
    return _BIDI_CONTROLS.sub("", text)


def sanitize_banner(value: str, max_length: int = 200) -> str:
    """Normalize a service banner, strip escapes/controls and truncate it."""
    text = sanitize_text(value)
    text = text.replace("\r\n", "\n").replace("\r", "\n").strip()
    return text[:max_length]


def sanitize_csv_cell(value: object) -> str:
    """Neutralize spreadsheet formula injection in a CSV cell."""
    raw = sanitize_text(str(value))
    needs_prefix = raw.startswith(_CSV_FORMULA_PREFIXES)
    text = raw.replace("\t", "").replace("\n", " ").strip()
    if needs_prefix or text.startswith(_CSV_FORMULA_PREFIXES):
        return "'" + text
    return text
