# Changelog

All notable changes to NetProbe are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-19

First tagged release of NetProbe.

### Added

- Asynchronous TCP connect scanner with configurable timeout (`-t`) and concurrency (`-c`).
- Asynchronous UDP scanner with built-in probes for DNS (53), SNMP (161), NTP (123) and UPnP/SSDP (1900).
- TCP banner grabbing (`-b`), decoded as UTF-8 and truncated to 200 characters.
- Built-in service table covering 80 TCP ports and 12 UDP ports (`--list-common`, `--udp-probes`).
- Port specification parser supporting single ports, ranges and comma-separated lists (`-r`).
- Multi-target scanning from a file (`-i`), ignoring blank lines and `#` comments.
- Four report writers: plain text, JSON, CSV and a self-contained dark-theme HTML report.
- Test suite with 96 `pytest` tests covering parsers, services, validators, target loading,
  all writers, TCP/UDP scanners against local loopback sockets, and end-to-end CLI runs.
- GitHub Actions CI workflow running the tests on Ubuntu (Python 3.10–3.14) and
  Windows (Python 3.12 and 3.14).
- `requirements-dev.txt` for test-only dependencies and a complete `.gitignore`.
- Overview image in `docs/` and expanded README with real sample output.

### Fixed

- Reports written `N/A` for end time and duration because the timer was stopped after the
  results file had already been saved.
- Hostnames with an empty or hyphen-terminated label (for example `example-.com` or
  `a..b.com`) were accepted by the validator.
- `--quiet` still printed per-port progress lines and open-port messages to stdout.
- UDP scanner used the deprecated `asyncio.get_event_loop()`; it now uses
  `asyncio.get_running_loop()` for compatibility with newer Python versions.

[1.0.0]: https://github.com/montazer-dev/NetProbe/releases/tag/v1.0.0
