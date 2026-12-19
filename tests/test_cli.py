import json
import socketserver
import subprocess
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCANNER = ROOT / "scanner.py"


def run_cli(*args, cwd=None, timeout=30):
    return subprocess.run(
        [sys.executable, str(SCANNER), *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=timeout,
        encoding="utf-8",
        errors="replace",
    )


class _BannerHandler(socketserver.BaseRequestHandler):
    def handle(self):
        try:
            self.request.sendall(b"SSH-2.0-CLI-Test\r\n")
            self.request.settimeout(0.2)
            try:
                self.request.recv(64)
            except OSError:
                pass
        except OSError:
            pass


class _ThreadedTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def _start_banner_server():
    server = _ThreadedTCPServer(("127.0.0.1", 0), _BannerHandler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, port


def _stop_server(server):
    server.shutdown()
    server.server_close()


def test_cli_help_lists_main_options():
    result = run_cli("--help")
    assert result.returncode == 0
    for flag in (
        "--common",
        "--scan",
        "--banner",
        "--format",
        "--list-common",
        "--udp-probes",
        "--version",
    ):
        assert flag in result.stdout


def test_cli_version():
    result = run_cli("--version")
    assert result.returncode == 0
    assert result.stdout.strip() == "NetProbe 1.0.0"


def test_cli_list_common_and_udp_probes():
    result = run_cli("--list-common")
    assert result.returncode == 0
    assert "SSH" in result.stdout
    assert "HTTPS" in result.stdout
    assert "UPnP" in result.stdout

    probes = run_cli("--udp-probes")
    assert probes.returncode == 0
    for service in ("DNS", "NTP", "SNMP", "UPnP"):
        assert service in probes.stdout
    assert probes.stdout.count("bytes") == 4


def test_cli_rejects_invalid_combinations_and_values():
    result = run_cli("--scan", "udp", "--banner", "127.0.0.1")
    assert result.returncode == 1
    assert "only supported for TCP" in result.stdout

    result = run_cli("127.0.0.1", "-c", "0")
    assert result.returncode == 1
    assert "Concurrency must be at least 1" in result.stdout

    result = run_cli("127.0.0.1", "-t", "0")
    assert result.returncode == 1
    assert "Timeout must be positive" in result.stdout


def test_cli_scans_local_server_and_writes_json(tmp_path):
    server, port = _start_banner_server()
    try:
        result = run_cli(
            "127.0.0.1",
            "-r",
            str(port),
            "-b",
            "-t",
            "0.5",
            "-q",
            "-f",
            "json",
            "-o",
            "scan.json",
            cwd=tmp_path,
        )
    finally:
        _stop_server(server)

    assert result.returncode == 0, result.stdout + result.stderr
    assert "1 open port(s) found." in result.stdout
    data = json.loads((tmp_path / "scan.json").read_text(encoding="utf-8"))
    assert data["target"] == "127.0.0.1"
    assert data["ip"] == "127.0.0.1"
    assert data["total_scanned"] == 1
    assert data["start_time"] != "N/A"
    assert data["end_time"] != "N/A"
    assert data["duration"] != "N/A"
    assert len(data["open_ports"]) == 1
    entry = data["open_ports"][0]
    assert entry["port"] == port
    assert entry["extra"] == "SSH-2.0-CLI-Test"


def test_cli_scans_multiple_targets_from_file(tmp_path):
    server, port = _start_banner_server()
    try:
        (tmp_path / "targets.txt").write_text(
            "# test targets\n127.0.0.1\nlocalhost\n", encoding="utf-8"
        )
        result = run_cli(
            "-i",
            "targets.txt",
            "-r",
            str(port),
            "-q",
            "-t",
            "0.5",
            "-f",
            "txt",
            cwd=tmp_path,
        )
    finally:
        _stop_server(server)

    assert result.returncode == 0, result.stdout + result.stderr
    assert "Loaded 2 target(s)" in result.stdout
    assert "All scans completed." in result.stdout

    for filename, target in (
        ("scan_127_0_0_1_tcp.txt", "127.0.0.1"),
        ("scan_localhost_tcp.txt", "localhost"),
    ):
        output = (tmp_path / filename).read_text(encoding="utf-8")
        assert f"Target         : {target}" in output
        assert f"Port {port} - " in output
        assert "[OPEN]" in output
        assert "Duration       : N/A" not in output
        assert "Scan ended     : N/A" not in output


def test_cli_scan_both_with_output_writes_two_reports(tmp_path):
    server, port = _start_banner_server()
    try:
        result = run_cli(
            "127.0.0.1",
            "--scan",
            "both",
            "-r",
            str(port),
            "-t",
            "0.2",
            "-q",
            "-o",
            "report",
            cwd=tmp_path,
        )
    finally:
        _stop_server(server)

    assert result.returncode == 0, result.stdout + result.stderr
    tcp_report = (tmp_path / "report_tcp.txt").read_text(encoding="utf-8")
    udp_report = (tmp_path / "report_udp.txt").read_text(encoding="utf-8")
    assert "[OPEN]" in tcp_report
    assert f"Port {port} - " in tcp_report
    assert "Target         : 127.0.0.1" in udp_report
    assert "Duration       : N/A" not in tcp_report
    assert "Duration       : N/A" not in udp_report
    assert "Results saved to 'report_tcp.txt'" in result.stdout
    assert "Results saved to 'report_udp.txt'" in result.stdout


def test_cli_html_report_output(tmp_path):
    server, port = _start_banner_server()
    try:
        result = run_cli(
            "127.0.0.1",
            "-r",
            str(port),
            "-b",
            "-t",
            "0.5",
            "-q",
            "-f",
            "html",
            "-o",
            "report",
            cwd=tmp_path,
        )
    finally:
        _stop_server(server)

    assert result.returncode == 0, result.stdout + result.stderr
    report = (tmp_path / "report.html").read_text(encoding="utf-8")
    assert "NetProbe — Port Scan Report" in report
    assert "SSH-2.0-CLI-Test" in report
    assert f">{port}<" in report
