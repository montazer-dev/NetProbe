from types import SimpleNamespace

import pytest

import scanner
from core import scanner_factory
from output import writer_factory
from targets import resolver


def _make_args(**overrides):
    values = {
        "scan": "tcp",
        "range": None,
        "common": True,
        "timeout": 0.3,
        "concurrency": 10,
        "banner": False,
        "quiet": True,
        "format": "txt",
        "output": None,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def _patch_scan_single_target(monkeypatch, calls, saved):
    async def fake_scan_ports(
        ip, ports, protocol="tcp", timeout=0.3, concurrency=500, banner=False, quiet=False
    ):
        calls.append(
            {
                "ip": ip,
                "protocol": protocol,
                "ports": list(ports),
                "banner": banner,
            }
        )
        return []

    def fake_resolve_target(target):
        return "127.0.0.1"

    def fake_save_results(
        target,
        ip,
        open_ports,
        total_scanned,
        start_time,
        end_time,
        duration,
        settings,
        fmt="txt",
        filename="scan_result",
    ):
        saved.append(
            {
                "filename": filename,
                "fmt": fmt,
                "settings": settings,
                "total_scanned": total_scanned,
                "start_time": start_time,
                "end_time": end_time,
                "duration": duration,
            }
        )
        return filename

    monkeypatch.setattr(scanner_factory, "scan_ports", fake_scan_ports)
    monkeypatch.setattr(resolver, "resolve_target", fake_resolve_target)
    monkeypatch.setattr(writer_factory, "save_results", fake_save_results)


def test_version_flag_prints_version_and_exits_zero(monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["scanner.py", "--version"])
    with pytest.raises(SystemExit) as excinfo:
        scanner.main()
    assert excinfo.value.code == 0
    assert capsys.readouterr().out.strip() == f"NetProbe {scanner.__version__}"


def test_both_common_scans_separate_tcp_and_udp_port_sets(monkeypatch, capsys):
    calls = []
    saved = []
    _patch_scan_single_target(monkeypatch, calls, saved)

    args = _make_args(scan="both", common=True)
    results = []
    scanner.scan_single_target("127.0.0.1", args, results)

    out = capsys.readouterr().out
    assert "Ports to scan: 80 TCP + 12 UDP port(s)." in out
    assert [(call["protocol"], len(call["ports"])) for call in calls] == [
        ("tcp", 80),
        ("udp", 12),
    ]
    assert [entry["total_scanned"] for entry in saved] == [80, 12]
    for entry in saved:
        assert entry["start_time"] != "N/A"
        assert entry["end_time"] != "N/A"
        assert entry["duration"] != "N/A"
    assert [entry["protocol"] for entry in results] == ["tcp", "udp"]


def test_both_with_output_writes_one_report_per_protocol(monkeypatch, capsys):
    calls = []
    saved = []
    _patch_scan_single_target(monkeypatch, calls, saved)

    args = _make_args(scan="both", common=False, range="80", output="report.html", format="html")
    scanner.scan_single_target("127.0.0.1", args, [])

    assert [entry["filename"] for entry in saved] == ["report_tcp.html", "report_udp.html"]
    out = capsys.readouterr().out
    assert "Results saved to 'report_tcp.html'" in out
    assert "Results saved to 'report_udp.html'" in out


def test_both_with_output_keeps_extension_per_protocol_for_custom_range(monkeypatch, capsys):
    calls = []
    saved = []
    _patch_scan_single_target(monkeypatch, calls, saved)

    args = _make_args(scan="both", common=False, range="22,80", output="demo", format="json")
    scanner.scan_single_target("127.0.0.1", args, [])

    assert [entry["filename"] for entry in saved] == ["demo_tcp", "demo_udp"]
    assert [call["ports"] for call in calls] == [[22, 80], [22, 80]]
    capsys.readouterr()


def test_single_protocol_keeps_output_name_unchanged(monkeypatch, capsys):
    calls = []
    saved = []
    _patch_scan_single_target(monkeypatch, calls, saved)

    args = _make_args(scan="tcp", common=False, range="80", output="report", format="txt")
    scanner.scan_single_target("127.0.0.1", args, [])

    assert [entry["filename"] for entry in saved] == ["report"]
    capsys.readouterr()
