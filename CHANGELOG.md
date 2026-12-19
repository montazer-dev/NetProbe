# Changelog

All notable changes to NetProbe are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-19

First tagged release of NetProbe.

### Added

- Asynchronous TCP connect scanner with configurable timeout (`-t`) and concurrency (`-c`).
- Asynchronous UDP scanner with built-in probes for DNS (53), SNMP (161), NTP (123) and UPnP/SSDP (1900).
- TCP banner grabbing (`-b`), decoded as UTF-8, sanitized and truncated to 200 characters;
  the read timeout is the same `-t` value used for connections.
- Built-in service table covering 80 TCP ports and 12 UDP ports (`--list-common`, `--udp-probes`).
- Port specification parser supporting single ports, ranges and comma-separated lists (`-r`).
- Multi-target scanning from a file (`-i`), ignoring blank lines and `#` comments.
- Four report writers: plain text, JSON, CSV and a self-contained dark-theme HTML report.
- Test suite with 115 `pytest` tests covering parsers, services, validators, target loading,
  all writers, sanitization, TCP/UDP scanners against local loopback sockets, and end-to-end
  CLI runs.
- GitHub Actions CI workflow running ruff and the test suite on Ubuntu (Python 3.10-3.14)
  and Windows (Python 3.12 and 3.14).
- `pyproject.toml` with project metadata, a `netprobe` console script, and pytest/ruff
  configuration, plus `requirements-dev.txt` and a complete `.gitignore`.
- `-V` / `--version` flag.
- Overview image in `docs/` and expanded README with real sample output.

### Security

- Service banners and other untrusted text are stripped of ANSI escape sequences, C0/C1
  control characters and Unicode bidirectional overrides before being shown in the
  terminal or written to TXT/HTML/CSV reports.
- CSV output neutralizes spreadsheet formula injection (`=`, `+`, `-`, `@`, tab/CR prefixes)
  by prefixing affected cells with `'`.
- Banner reads no longer run while holding the scanner's result lock, so a slow banner
  cannot stall progress updates or other open ports.

### Fixed

- `--scan both` with `-o NAME` wrote both protocols to the same filename, so the UDP
  report overwrote the TCP report. Reports are now written as `NAME_tcp` and `NAME_udp`.
- `--common --scan both` scanned the 85-port TCP/UDP union on both protocols; each
  protocol now scans its own common list (80 TCP, 12 UDP).
- `--banner` used a hard-coded 2-second read timeout instead of `-t`.
- Reports written `N/A` for end time and duration because the timer was stopped after the
  results file had already been saved.
- Hostnames with an empty or hyphen-terminated label (for example `example-.com` or
  `a..b.com`) were accepted by the validator.
- `--quiet` still printed per-port progress lines and open-port messages to stdout.
- UDP scanner used the deprecated `asyncio.get_event_loop()`; it now uses
  `asyncio.get_running_loop()` for compatibility with newer Python versions.
- `ruff` lint issues (unused imports, deprecated typing aliases, broad `except Exception`).

[1.0.0]: https://github.com/montazer-dev/NetProbe/releases/tag/v1.0.0
