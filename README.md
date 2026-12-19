# 🔍 NetProbe

[![CI](https://github.com/montazer-dev/NetProbe/actions/workflows/ci.yml/badge.svg)](https://github.com/montazer-dev/NetProbe/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-blue.svg)
![Dependencies](https://img.shields.io/badge/Dependencies-Zero-2ea44f)
![Asyncio](https://img.shields.io/badge/Built%20with-asyncio-3776AB)

![NetProbe overview](docs/netprobe-overview.png)

A high-performance, asynchronous TCP/UDP port scanner built with pure Python. Zero external dependencies — just `asyncio` and `socket`.

## ✨ Features

- ⚡ **Async I/O** — scans with configurable concurrency (default: 500 simultaneous connection attempts)
- 🔌 **TCP Scan** — TCP connect scan with service-name mapping
- 📡 **UDP Scan** — UDP probe scan with built-in payloads for DNS, SNMP, NTP and UPnP
- 🎯 **Banner Grabbing** — captures service banners from open TCP ports (optional, `-b`)
- 📂 **Multiple Output Formats** — TXT, JSON, CSV and a self-contained HTML report
- 🗂️ **Multi-Target Scanning** — scan multiple hosts from a file
- 🏷️ **Service Detection** — maps 80 common TCP ports and 12 UDP ports to service names
- 📊 **Real-Time Progress** — watch progress and open ports appear as they are discovered
- 🔧 **Fully Configurable** — custom port ranges, timeout, concurrency and output file
- 🛡️ **Error Handling** — handles timeouts, refused connections, unresolvable hosts and bad input gracefully

## 📦 Requirements

- Python **3.10 or newer** (CI runs on 3.10–3.14)
- No `pip install` needed — NetProbe uses only the Python standard library
- `pytest` is needed only to run the test suite (see [Testing](#-testing))

## 🚀 Quick Start

```bash
# Clone & enter
git clone https://github.com/montazer-dev/NetProbe.git
cd NetProbe

# Scan common ports
python scanner.py scanme.nmap.org --common

# Scan a specific range
python scanner.py 192.168.1.1 -r 1-1024

# Banner grabbing
python scanner.py 192.168.1.10 -r 21,22,25,80,443,8080 -b

# UDP scan (no root / raw sockets required)
python scanner.py 192.168.1.1 --scan udp --common

# HTML report
python scanner.py 192.168.1.1 --common -f html -o report
```

> Only scan systems you own or have explicit permission to test. `scanme.nmap.org` is a host Nmap provides specifically for testing; respect its usage policy.

---

## 📋 Usage

```
python scanner.py [TARGET] [OPTIONS]
```

### Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `TARGET` | IP address or hostname | Prompted if omitted |
| `-i`, `--input-file` | File with targets (one per line, `#` comments and blank lines ignored) | — |

### Options

| Option | Description | Default |
|--------|-------------|---------|
| `-r`, `--range` | Port range (`80`, `1-1024`, `22,80,443,8000-8100`) | `1-65535` |
| `--common` | Scan common ports (80 TCP or 12 UDP) | Off |
| `--scan` | Protocol: `tcp`, `udp`, `both` | `tcp` |
| `-t`, `--timeout` | Connection timeout in seconds | `0.3` |
| `-c`, `--concurrency` | Max simultaneous connections | `500` |
| `-b`, `--banner` | Grab banners from open TCP ports | Off |
| `-f`, `--format` | Output format: `txt`, `json`, `csv`, `html` | `txt` |
| `-o`, `--output` | Output filename (extension is added if missing) | `scan_<target>_<protocol>` |
| `-q`, `--quiet` | Show only scan summary and saved file path | Off |
| `--list-common` | List all common ports and exit | — |
| `--udp-probes` | List built-in UDP probe payloads and exit | — |
| `-V`, `--version` | Print the NetProbe version and exit | — |

`-r` takes precedence over `--common`. With `--scan both`, each protocol scans its own port set (with `--common`: 80 TCP and 12 UDP), TCP runs first and then UDP, and one report is written per protocol. If you also pass `-o report.html`, the files are named `report_tcp.html` and `report_udp.html` so one report cannot overwrite the other. Banner grabbing applies to TCP only.

---

## 📊 Example Output

Actual output from scanning a local test server on `127.0.0.1` (no external host was scanned):

```text
$ python scanner.py 127.0.0.1 -r 21-25,8000,8080 -b -t 0.5

[*] Target resolved: 127.0.0.1 -> 127.0.0.1
[*] Scan mode: custom
[*] Ports to scan: 7 port(s).

==================================================
[*] Starting TCP scan...
[*] Timeout: 0.5s | Concurrency: 500

[OPEN] Port 21 - FTP - 220 (vsFTPd 3.0.5)
[OPEN] Port 22 - SSH - SSH-2.0-OpenSSH_9.6p1 Ubuntu-3ubuntu13
[OPEN] Port 25 - SMTP - 220 mail.lab.local ESMTP Postfix
[OPEN] Port 8000 - HTTP-Alt-8000 - HTTP/1.1 200 OK ... Server: nginx/1.24.0 (Ubuntu) ...
[OPEN] Port 8080 - HTTP-Alt-8080 - HTTP/1.1 200 OK ... Server: Apache/2.4.58 (Ubuntu) ...

[*] TCP scan complete. 5 open port(s) found.
[+] Results saved to 'scan_127_0_0_1_tcp.txt'

==================================================
[*] All scans completed.
[*] Start: 2026-12-19 10:51:34
[*] End:   2026-12-19 10:51:34
[*] Duration: 0:00:00.504697

[*] Done.
```

Multi-line HTTP banners are printed in full by the live output; they are shortened with `...` in this README only.

---

## 📁 Output Formats

Reports are written to the current working directory by default using the name `scan_<target>_<protocol>.<ext>`, or to the name given with `-o`.

### TXT (default)

```text
============================================================
          SIMPLE PORT SCANNER RESULTS
============================================================

  Target         : 127.0.0.1
  Resolved IP    : 127.0.0.1
  Total scanned  : 7
  Scan started   : 2026-12-19 10:51:34
  Scan ended     : 2026-12-19 10:51:35
  Duration       : 0:00:00.503691
------------------------------------------------------------

Open ports:

  [OPEN] Port 21 - FTP (220 (vsFTPd 3.0.5))
  [OPEN] Port 22 - SSH (SSH-2.0-OpenSSH_9.6p1 Ubuntu-3ubuntu13)
  [OPEN] Port 25 - SMTP (220 mail.lab.local ESMTP Postfix)
  ...
============================================================
```

### JSON

Abridged example (the real file contains every open port and is UTF-8, not ASCII-escaped):

```json
{
  "target": "127.0.0.1",
  "ip": "127.0.0.1",
  "total_scanned": 7,
  "start_time": "2026-12-19 10:51:35",
  "end_time": "2026-12-19 10:51:35",
  "duration": "0:00:00.503065",
  "open_ports": [
    {
      "port": 21,
      "service": "FTP",
      "extra": "220 (vsFTPd 3.0.5)"
    },
    {
      "port": 22,
      "service": "SSH",
      "extra": "SSH-2.0-OpenSSH_9.6p1 Ubuntu-3ubuntu13"
    }
  ]
}
```

`extra` holds the banner for TCP open ports, or the UDP status (`open` / `open/filtered`) for UDP results.

### CSV

```csv
port,service,extra
21,FTP,220 (vsFTPd 3.0.5)
22,SSH,SSH-2.0-OpenSSH_9.6p1 Ubuntu-3ubuntu13
25,SMTP,220 mail.lab.local ESMTP Postfix
8000,HTTP-Alt-8000,"HTTP/1.1 200 OK
Server: nginx/1.24.0 (Ubuntu)
Content-Type: text/html
Content-Length: 0"
```

### HTML

A single-file, self-contained report with a dark responsive theme and print styles. It has no external assets and escapes all dynamic values (target, service, banner). Example: `python scanner.py 127.0.0.1 --common -f html -o report` writes `report.html`.

For UDP scans, the HTML report shows the UDP status (`open` / `open/filtered`) in the details column.

---

## 🏷️ Recognized Services

The scanner ships with a built-in table of **80 TCP ports** and **12 UDP ports** (85 unique port numbers). Highlights:

| Category | Services |
|----------|----------|
| **Web** | HTTP (80), HTTPS (443), HTTP-Alt-8000, HTTP-Alt-8080, HTTP-Alt-8888, HTTPS-Alt (8443) |
| **Email** | SMTP (25), SMTP-Submission (587), SMTPS (465), POP3 (110), POP3S (995), IMAP (143), IMAPS (993) |
| **File Transfer** | FTP (20, 21), TFTP (69), SMB (445), NFS (2049), Rsync (873) |
| **Databases** | MySQL (3306), PostgreSQL (5432), MongoDB (27017), Redis (6379), MSSQL (1433), Oracle (1521), Elasticsearch (9200), Cassandra (9042) |
| **Remote Access** | SSH (22), Telnet (23), RDP (3389), VNC (5900) |
| **DevOps & Cloud** | Docker (2375, 2376), K8s-API (6443), Kafka (9092), RabbitMQ (5672), ZooKeeper (2181), WebLogic (7001) |
| **Windows** | NetBIOS (137–139), SMB (445), WinRM-HTTP (5985), WinRM-HTTPS (5986) |
| **Infrastructure** | DNS (53), LDAP (389), LDAPS (636), Kerberos (88), NTP (123), SNMP (161), BGP (179) |

Run `python scanner.py --list-common` to see the full table. UDP service names are looked up in the UDP table first, then fall back to TCP names, then `Unknown`.

**Built-in UDP probes** (other UDP ports receive a single zero byte): DNS (53), SNMP (161), NTP (123), UPnP/SSDP (1900). Run `python scanner.py --udp-probes` to list them.

---

## ⚡ Performance

Scan time depends on the target, network latency, `--timeout` and `--concurrency`. NetProbe uses a non-blocking event loop with a semaphore that caps in-flight probes at `-c`; lower `-t` speeds up scanning of filtered hosts at the cost of missing slow replies.

Measured on a local loopback target (Windows, Python 3.12, default `-t 0.3 -c 500`) — loopback answers are faster than most real networks, so treat these as a lower bound:

| Ports | Time |
|-------|------|
| 1,024 | ~1.4 seconds |
| 65,535 | ~44 seconds |

Useful tuning starting points:

- Fast local/LAN scans: `-t 0.2 -c 1000`
- Internet hosts with packet loss: `-t 1.0 -c 200`
- UDP scans: `-t 1.0` or higher (UDP replies are often slower than TCP handshakes)

*Times vary by network conditions and target configuration; benchmark your own targets before relying on any estimate.*

---

## 🗂️ Project Structure

```text
NetProbe/
├── scanner.py                  # CLI entry point
├── pyproject.toml              # Package metadata, `netprobe` script, pytest/ruff config
├── requirements-dev.txt        # Test & lint dependencies (pytest, pytest-cov, ruff)
├── CHANGELOG.md
├── README.md
├── LICENSE
├── .github/
│   └── workflows/
│       └── ci.yml              # GitHub Actions: tests on Linux + Windows
├── docs/
│   └── netprobe-overview.png
├── core/
│   ├── __init__.py
│   ├── tcp_scanner.py          # Async TCP scanner + banner grabbing
│   ├── udp_scanner.py          # Async UDP scanner + built-in probes
│   └── scanner_factory.py      # Protocol dispatcher
├── ports/
│   ├── __init__.py
│   ├── services.py             # 80 TCP + 12 UDP service mappings
│   └── port_parser.py          # Port range parser
├── targets/
│   ├── __init__.py
│   ├── resolver.py             # DNS resolution
│   └── file_loader.py          # Multi-target file loader
├── output/
│   ├── __init__.py
│   ├── txt_writer.py           # Plain text output
│   ├── json_writer.py          # JSON output
│   ├── csv_writer.py           # CSV output
│   ├── html_writer.py          # Self-contained HTML report
│   └── writer_factory.py       # Format dispatcher
├── utils/
│   ├── __init__.py
│   ├── progress.py             # Real-time progress tracker
│   ├── timer.py                # Scan timer
│   ├── sanitize.py             # Banner / terminal / CSV sanitization
│   └── validators.py           # IP / hostname / port validation
└── tests/
    ├── conftest.py
    ├── test_cli.py             # End-to-end CLI runs against loopback servers
    ├── test_port_parser.py
    ├── test_scanner_cli.py     # CLI flow tests with mocked scans
    ├── test_sanitize.py
    ├── test_services.py
    ├── test_targets.py
    ├── test_tcp_scanner.py
    ├── test_udp_scanner.py
    ├── test_utils_and_cli_helpers.py
    ├── test_validators.py
    └── test_writers.py
```

---

## 📝 Examples

```bash
# Basic TCP scan
python scanner.py scanme.nmap.org --common

# Scan a custom range
python scanner.py 192.168.1.1 -r 1-1024

# Banner grabbing
python scanner.py scanme.nmap.org -r 22,80,443 --banner

# UDP scan (DNS, SNMP, etc.)
python scanner.py 192.168.1.1 --scan udp --common

# TCP + UDP together (writes one report per protocol)
python scanner.py 192.168.1.1 --scan both --common

# JSON output
python scanner.py 192.168.1.1 --common -f json -o result.json

# HTML report
python scanner.py 192.168.1.1 --common -f html -o report.html

# Quiet mode (summary only)
python scanner.py 192.168.1.1 --common -q

# Performance tuning
python scanner.py 192.168.1.1 --common -t 0.2 -c 1000

# Scan multiple targets from a file
printf '192.168.1.1\n192.168.1.2\n' > targets.txt
python scanner.py -i targets.txt --common
```

---

## 🧪 Testing

The test suite (115 tests) is self-contained: scanner tests start temporary loopback servers and never touch external hosts.

```bash
python -m pip install -r requirements-dev.txt
python -m ruff check .
python -m pytest -q
```

Optional coverage report:

```bash
python -m pytest -q --cov=core --cov=ports --cov=targets --cov=output --cov=utils --cov=scanner --cov-report=term-missing
```

Coverage includes port-range parsing, service tables, validators, target loading/resolution, timer/progress helpers, sanitization, all four report writers (including HTML escaping and CSV formula neutralization), TCP/UDP scanning against local sockets, and end-to-end CLI runs. CI runs ruff and the suite on Ubuntu (Python 3.10–3.14) and Windows (Python 3.12 and 3.14).

An optional `pyproject.toml` is included: `python -m pip install .` installs the package and a `netprobe` console command with the same arguments as `python scanner.py`.

See [CHANGELOG.md](CHANGELOG.md) for release history.

---

## 🔧 How It Works

The scanner uses Python's `asyncio` for non-blocking I/O. Each port is probed by a coroutine gated by an `asyncio.Semaphore`, so at most `--concurrency` connections are in flight at once.

**TCP:** full connect scan with `asyncio.open_connection()`. A successful connection means the port is open; refused connections, timeouts and socket errors are treated as closed/filtered.

**Banner:** after a port is found open, NetProbe connects again (outside the result lock, so slow banners cannot block other ports), sends `\r\n` and waits up to `-t` seconds for a response. The banner is decoded as UTF-8 (invalid bytes replaced), stripped of ANSI escape sequences, control characters and bidirectional overrides, and truncated to 200 characters. The same sanitization is applied in TXT, HTML and CSV reports; CSV cells that begin with a spreadsheet formula character are prefixed with `'`.

**UDP:** sends a service-specific probe (or a single zero byte) on a connected UDP socket. A reply means `open`; an explicit connection-refused error means `closed`; no reply within the timeout means `open/filtered`. Because NetProbe does not use raw sockets, it relies on the OS reporting ICMP port-unreachable on the connected socket, and results can vary by platform. On Windows, closed UDP ports often look like `open/filtered` instead of `closed`.

**Output:** ports are sorted numerically, and the selected writer formats the results. Output uses the timer snapshot taken when the scan finishes, so the report includes real start/end times and duration.

---

## ⚠️ Disclaimer

This tool is for **educational purposes and authorized security testing only**. Always obtain **explicit written permission** before scanning any network or system you do not own or administer. Unauthorized port scanning may violate laws and terms of service.

---

## 👤 Author

**Mohammadreza Montazerfaraj**

- GitHub: [@montazer-dev](https://github.com/montazer-dev)
- Email: m.montazerf@gmail.com

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- Inspired by [Nmap](https://nmap.org/) — the gold standard of port scanners
- Built with Python's `asyncio` library
- Service mappings based on IANA port assignments and common usage
