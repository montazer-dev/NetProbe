```markdown
# 🔍 NetProbe

[![Python](https://img.shields.io/badge/Python-3.7%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![No Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)]()
[![Author](https://img.shields.io/badge/author-montazer--dev-orange)](https://github.com/montazer-dev)

A high-performance, asynchronous TCP/UDP port scanner built with pure Python. Zero external dependencies — just `asyncio` and `socket`.

---

## ✨ Features

- ⚡ **Blazing Fast** — async I/O with configurable concurrency (default: 500 simultaneous connections)
- 🔌 **TCP Scan** — full TCP connect scan with real-time service detection
- 📡 **UDP Scan** — UDP probe scan with built-in payloads for DNS, SNMP, NTP, UPnP
- 🎯 **Banner Grabbing** — captures service banners from open TCP ports
- 📂 **Multiple Output Formats** — TXT, JSON, CSV, HTML
- 🗂️ **Multi-Target Scanning** — scan multiple hosts from a file
- 🏷️ **Service Detection** — identifies 80+ well-known services
- 📊 **Real-Time Progress** — watch open ports appear as they're discovered
- 🔧 **Fully Configurable** — custom port ranges, timeout, concurrency
- 🛡️ **Error Handling** — graceful handling of timeouts, refused connections, DNS failures

---

## 📦 Requirements

- **Python 3.7** or higher
- No `pip install` needed — uses only the standard library

---

## 🚀 Quick Start

```bash
# Clone & enter
git clone https://github.com/montazer-dev/NetProbe.git
cd NetProbe

# Scan common ports
python scanner.py scanme.nmap.org --common

# Scan specific range
python scanner.py 192.168.1.1 -r 1-1024

# UDP scan
python scanner.py 8.8.8.8 --scan udp --common
```

---

## 📋 Usage

```
python scanner.py [TARGET] [OPTIONS]
```

### Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `TARGET` | IP address or hostname | Prompted if omitted |
| `-i`, `--input-file` | File with targets (one per line) | — |

### Options

| Option | Description | Default |
|--------|-------------|---------|
| `-r`, `--range` | Port range (`80`, `1-1024`, `22,80,443,8000-8100`) | `1-65535` |
| `--common` | Scan well-known ports (~80 TCP + ~12 UDP) | Off |
| `--scan` | Protocol: `tcp`, `udp`, `both` | `tcp` |
| `-t`, `--timeout` | Connection timeout (seconds) | `0.3` |
| `-c`, `--concurrency` | Max simultaneous connections | `500` |
| `-b`, `--banner` | Grab banners from open TCP ports | Off |
| `-f`, `--format` | Output format: `txt`, `json`, `csv`, `html` | `txt` |
| `-o`, `--output` | Output filename | Auto-generated |
| `-q`, `--quiet` | Show only final summary | Off |
| `--list-common` | List all common ports and exit | — |
| `--udp-probes` | List UDP probe payloads and exit | — |

---

## 📊 Example Output

```
[*] Target resolved: google.com -> 216.239.38.120
[*] Scan mode: common
[*] Ports to scan: 80 port(s).

==================================================
[*] Starting TCP scan...
[*] Timeout: 0.3s | Concurrency: 500

[OPEN] Port 80 - HTTP
[OPEN] Port 443 - HTTPS

[*] TCP scan complete. 2 open port(s) found.
[+] Results saved to 'scan_google_com_tcp.txt'
[*] Duration: 0:00:00.324036
```

---

## 📁 Output Formats

### TXT (default)
```
============================================================
          SIMPLE PORT SCANNER RESULTS
============================================================

  Target         : scanme.nmap.org
  Resolved IP    : 45.33.32.156
  Protocol       : TCP
  Total scanned  : 80
  Duration       : 0:00:00.342156
------------------------------------------------------------

Open ports:

  [OPEN] Port 22 - SSH
  [OPEN] Port 80 - HTTP
  [OPEN] Port 443 - HTTPS

============================================================
```

### JSON
```json
{
  "target": "scanme.nmap.org",
  "ip": "45.33.32.156",
  "total_scanned": 80,
  "duration": "0:00:00.342156",
  "open_ports": [
    {"port": 22, "service": "SSH"},
    {"port": 80, "service": "HTTP"},
    {"port": 443, "service": "HTTPS"}
  ]
}
```

### CSV
```csv
port,service
22,SSH
80,HTTP
443,HTTPS
```

### HTML
A styled, responsive HTML report with dark theme and print support. Open `result.html` in any browser.

---

## 🏷️ Recognized Services

The scanner identifies **80+ common services** including:

| Category | Services |
|----------|----------|
| **Web** | HTTP (80), HTTPS (443), HTTP-Alt (8080, 8888), HTTPS-Alt (8443) |
| **Email** | SMTP (25), SMTPS (465), POP3 (110), POP3S (995), IMAP (143), IMAPS (993) |
| **File Transfer** | FTP (20, 21), TFTP (69), SMB (445), NFS (2049), Rsync (873) |
| **Databases** | MySQL (3306), PostgreSQL (5432), MongoDB (27017), Redis (6379), MSSQL (1433), Oracle (1521), Elasticsearch (9200), Cassandra (9042) |
| **Remote Access** | SSH (22), Telnet (23), RDP (3389), VNC (5900) |
| **DevOps & Cloud** | Docker (2375, 2376), Kubernetes (6443), Kafka (9092), RabbitMQ (5672), ZooKeeper (2181), WebLogic (7001) |
| **Windows** | NetBIOS (137-139), SMB (445), WinRM (5985, 5986) |
| **Infrastructure** | DNS (53), LDAP (389), LDAPS (636), Kerberos (88), NTP (123), SNMP (161), BGP (179) |

Run `python scanner.py --list-common` to see the full list.

---

## ⚡ Performance

| Ports | Time (approx) |
|-------|---------------|
| 80 | ~0.3 seconds |
| 1,024 | ~2-3 seconds |
| 65,535 | ~30-60 seconds |

*Based on default settings: 500 concurrent, 0.3s timeout. Results vary by network latency and target.*

---

## 🗂️ Project Structure

```
NetProbe/
├── scanner.py              # CLI entry point
├── README.md
│
├── core/
│   ├── __init__.py
│   ├── tcp_scanner.py      # Async TCP scanner
│   ├── udp_scanner.py      # Async UDP scanner (+ probes)
│   └── scanner_factory.py  # Protocol dispatcher
│
├── ports/
│   ├── __init__.py
│   ├── services.py         # 80+ service mappings
│   └── port_parser.py      # Port range parser
│
├── targets/
│   ├── __init__.py
│   ├── resolver.py         # DNS resolution
│   └── file_loader.py      # Multi-target file loader
│
├── output/
│   ├── __init__.py
│   ├── txt_writer.py       # Plain text output
│   ├── json_writer.py      # JSON output
│   ├── csv_writer.py       # CSV output
│   ├── html_writer.py      # HTML output (dark theme)
│   └── writer_factory.py   # Format dispatcher
│
└── utils/
    ├── __init__.py
    ├── progress.py         # Real-time progress tracker
    ├── timer.py            # Scan duration timer
    └── validators.py       # IP/port/hostname validation
```

---

## 📝 Examples

```bash
# Basic TCP scan
python scanner.py scanme.nmap.org --common

# Scan custom range
python scanner.py 192.168.1.1 -r 1-1024

# Banner grabbing
python scanner.py scanme.nmap.org -r 22,80,443 --banner

# UDP scan (DNS, SNMP, etc.)
python scanner.py 8.8.8.8 --scan udp --common

# TCP + UDP together
python scanner.py target.com --scan both --common

# JSON output
python scanner.py target.com --common -f json -o result.json

# HTML report
python scanner.py target.com --common -f html -o report.html

# Quiet mode (summary only)
python scanner.py target.com --common -q

# Performance tuning
python scanner.py target.com --common -t 0.2 -c 1000

# Scan multiple targets from file
echo "target1.com" > targets.txt
echo "target2.com" >> targets.txt
python scanner.py -i targets.txt --common
```

---

## 🔧 How It Works

The scanner uses Python's `asyncio` for non-blocking I/O, allowing thousands of concurrent TCP connection attempts and UDP probes. Each port is checked with configurable timeout and concurrency limits.

**TCP:** Full connect scan — `asyncio.open_connection()`  
**UDP:** Datagram probes with service-specific payloads — ICMP error analysis  
**Banner:** Sends a newline probe to open TCP ports and reads the response

---

## ⚠️ Disclaimer

This tool is for **educational purposes and authorized security testing only**. Always obtain **explicit written permission** before scanning any network or system you do not own or administer. Unauthorized port scanning may violate laws and terms of service.

---

## 👤 Author

**Mohammadreza Montazerfaraj**

- GitHub: [@montazer-dev](https://github.com/montazer-dev)

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- Inspired by [Nmap](https://nmap.org/) — the gold standard of port scanners
- Built with Python's awesome `asyncio` library
- Service mappings based on IANA port assignments and common usage

