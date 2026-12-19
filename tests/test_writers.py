import csv
import json

from output.writer_factory import WRITERS, list_formats, save_results

SAMPLE_PORTS = [
    (22, "SSH", "SSH-2.0-OpenSSH_9.6"),
    (80, "HTTP", ""),
    (443, "HTTPS", "TLS"),
]


def _save(
    tmp_path,
    fmt,
    ports=None,
    filename="report",
    target="127.0.0.1",
    ip="127.0.0.1",
):
    return save_results(
        target=target,
        ip=ip,
        open_ports=SAMPLE_PORTS if ports is None else ports,
        total_scanned=100,
        start_time="2026-12-19 10:00:00",
        end_time="2026-12-19 10:00:01",
        duration="0:00:01",
        settings={"protocol": "tcp", "mode": "custom", "banner": True},
        fmt=fmt,
        filename=str(tmp_path / filename),
    )


def test_list_formats_and_registry():
    assert list_formats() == ["csv", "html", "json", "txt"]
    assert set(WRITERS) == {"txt", "json", "csv", "html"}


def test_txt_writer_report(tmp_path):
    path = _save(tmp_path, "txt")
    assert path.endswith("report.txt")
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    assert "SIMPLE PORT SCANNER RESULTS" in text
    assert "Target         : 127.0.0.1" in text
    assert "Total scanned  : 100" in text
    assert "  [OPEN] Port 22 - SSH (SSH-2.0-OpenSSH_9.6)\n" in text
    assert "  [OPEN] Port 80 - HTTP\n" in text
    assert "No open ports found." not in text


def test_txt_writer_no_open_ports(tmp_path):
    path = _save(tmp_path, "txt", ports=[])
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    assert "No open ports found." in text
    assert "[OPEN]" not in text


def test_json_writer_report(tmp_path):
    path = _save(tmp_path, "json")
    assert path.endswith("report.json")
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    assert data["target"] == "127.0.0.1"
    assert data["ip"] == "127.0.0.1"
    assert data["total_scanned"] == 100
    assert data["duration"] == "0:00:01"
    assert data["start_time"] == "2026-12-19 10:00:00"
    assert data["end_time"] == "2026-12-19 10:00:01"
    assert data["open_ports"] == [
        {"port": 22, "service": "SSH", "extra": "SSH-2.0-OpenSSH_9.6"},
        {"port": 80, "service": "HTTP", "extra": ""},
        {"port": 443, "service": "HTTPS", "extra": "TLS"},
    ]


def test_json_writer_keeps_unicode_readable(tmp_path):
    path = _save(
        tmp_path,
        "json",
        ports=[(8080, "HTTP-Alt", "سرور آزمایشی")],
        target="آزمایش",
        ip="127.0.0.1",
    )
    with open(path, encoding="utf-8") as handle:
        raw = handle.read()
    assert "آزمایش" in raw
    assert "سرور آزمایشی" in raw


def test_csv_writer_report(tmp_path):
    path = _save(tmp_path, "csv")
    assert path.endswith("report.csv")
    with open(path, encoding="utf-8", newline="") as handle:
        rows = list(csv.reader(handle))
    assert rows == [
        ["port", "service", "extra"],
        ["22", "SSH", "SSH-2.0-OpenSSH_9.6"],
        ["80", "HTTP", ""],
        ["443", "HTTPS", "TLS"],
    ]


def test_html_writer_is_styled_and_self_contained(tmp_path):
    path = _save(tmp_path, "html")
    assert path.endswith("report.html")
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    assert text.startswith("<!DOCTYPE html>")
    assert '<html lang="en">' in text
    assert "NetProbe — Port Scan Report" in text
    assert "@media print" in text
    assert "TCP scan" in text
    assert ">22<" in text
    assert "SSH-2.0-OpenSSH_9.6" in text
    assert "No banner" in text
    assert "&lt;style" not in text


def test_html_writer_escapes_user_controlled_content(tmp_path):
    path = _save(
        tmp_path,
        "html",
        ports=[(8080, "HTTP-Alt", "<script>alert('banner')</script> & <b>x</b>")],
        target='host"><script>alert(1)</script>',
    )
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    assert "<script>alert" not in text
    assert "&lt;script&gt;alert" in text
    assert "&quot;&gt;&lt;script&gt;" in text
    assert "&amp; &lt;b&gt;x&lt;/b&gt;" in text


def test_html_writer_handles_empty_results(tmp_path):
    path = _save(tmp_path, "html", ports=[])
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    assert "No open ports found." in text
    assert "No banner" not in text


def test_writer_adds_missing_extension_and_keeps_existing(tmp_path):
    added = _save(tmp_path, "json", filename="custom")
    assert added == str(tmp_path / "custom.json")
    kept = _save(tmp_path, "html", filename="custom.html")
    assert kept == str(tmp_path / "custom.html")
    assert (tmp_path / "custom.html").exists()


def test_unknown_format_falls_back_to_txt(tmp_path):
    path = _save(tmp_path, "xml", filename="fallback")
    assert path == str(tmp_path / "fallback.txt")
    with open(path, encoding="utf-8") as handle:
        assert "SIMPLE PORT SCANNER RESULTS" in handle.read()


def test_csv_writer_neutralizes_formula_injection(tmp_path):
    path = _save(
        tmp_path,
        "csv",
        ports=[(8080, "+HTTP", "=HYPERLINK(\"http://evil.example\")")],
    )
    with open(path, encoding="utf-8", newline="") as handle:
        rows = list(csv.reader(handle))
    assert rows[1] == ["8080", "'+HTTP", "'=HYPERLINK(\"http://evil.example\")"]


def test_csv_writer_strips_terminal_escapes(tmp_path):
    path = _save(
        tmp_path,
        "csv",
        ports=[(22, "SSH", "\x1b[31mSSH-2.0-Evil\x1b[0m\x07")],
    )
    with open(path, encoding="utf-8", newline="") as handle:
        rows = list(csv.reader(handle))
    assert rows[1][2] == "SSH-2.0-Evil"


def test_txt_writer_strips_terminal_escapes(tmp_path):
    path = _save(
        tmp_path,
        "txt",
        ports=[(22, "SSH", "\x1b[31mSSH-2.0-Evil\x1b[0m\x07")],
        target="\x1b[31m127.0.0.1",
    )
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    assert "\x1b" not in text
    assert "\x07" not in text
    assert "Target         : 127.0.0.1" in text
    assert "  [OPEN] Port 22 - SSH (SSH-2.0-Evil)\n" in text


def test_html_writer_strips_control_characters(tmp_path):
    path = _save(
        tmp_path,
        "html",
        ports=[(22, "SSH", "bad\x1b[31m\x07banner")],
    )
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    assert "\x1b" not in text
    assert "\x07" not in text
    assert "badbanner" in text
