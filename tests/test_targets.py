import socket

import pytest

from targets import resolver as resolver_module
from targets.file_loader import load_targets_from_file
from targets.resolver import resolve_target, resolve_targets


def test_load_targets_skips_blanks_and_comments(tmp_path):
    targets_file = tmp_path / "targets.txt"
    targets_file.write_text(
        "# comment\n\nexample.com\n  192.168.1.1  \n\n  # another\nlocalhost\n",
        encoding="utf-8",
    )
    assert load_targets_from_file(str(targets_file)) == [
        "example.com",
        "192.168.1.1",
        "localhost",
    ]


def test_load_targets_missing_file_exits(tmp_path, capsys):
    with pytest.raises(SystemExit) as excinfo:
        load_targets_from_file(str(tmp_path / "missing.txt"))
    assert excinfo.value.code == 1
    assert "File not found" in capsys.readouterr().out


def test_load_targets_empty_file_exits(tmp_path, capsys):
    targets_file = tmp_path / "empty.txt"
    targets_file.write_text("# only comments\n\n", encoding="utf-8")
    with pytest.raises(SystemExit) as excinfo:
        load_targets_from_file(str(targets_file))
    assert excinfo.value.code == 1
    assert "No valid targets" in capsys.readouterr().out


def test_resolve_target_returns_ip_literal():
    assert resolve_target("127.0.0.1") == "127.0.0.1"


def test_resolve_target_resolves_hostname(monkeypatch):
    monkeypatch.setattr(socket, "gethostbyname", lambda host: "93.184.216.34")
    assert resolve_target("example.com") == "93.184.216.34"


def test_resolve_target_unknown_host_exits(monkeypatch, capsys):
    def fail(host):
        raise socket.gaierror("unknown host")

    monkeypatch.setattr(socket, "gethostbyname", fail)
    with pytest.raises(SystemExit) as excinfo:
        resolve_target("no-such-host.invalid")
    assert excinfo.value.code == 1
    assert "Could not resolve hostname" in capsys.readouterr().out


def test_resolve_targets_skips_unresolvable_targets(monkeypatch):
    def fake_resolve(target):
        if target == "bad.invalid":
            raise SystemExit(1)
        return "10.0.0.1"

    monkeypatch.setattr(resolver_module, "resolve_target", fake_resolve)
    assert resolve_targets(["ok.example", "bad.invalid"]) == [("ok.example", "10.0.0.1")]
