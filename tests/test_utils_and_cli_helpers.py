import re
from types import SimpleNamespace

import scanner
from ports.services import get_common_ports
from utils.progress import ProgressTracker
from utils.timer import ScanTimer


def test_timer_reports_not_available_before_start():
    timer = ScanTimer()
    assert timer.start_time_str == "N/A"
    assert timer.end_time_str == "N/A"
    assert timer.duration_str == "N/A"


def test_timer_start_stop_and_duration():
    timer = ScanTimer()
    start = timer.start()
    end = timer.stop()
    assert start <= end
    assert timer.start_time_str != "N/A"
    assert timer.end_time_str != "N/A"
    assert re.match(r"^\d+:\d{2}:\d{2}(\.\d+)?$", timer.duration_str)


def test_progress_tracker_output_and_reset(capsys):
    progress = ProgressTracker(4, "ports")
    progress.update(2)
    out = capsys.readouterr().out
    assert "2/4 ports scanned" in out
    assert "50.0%" in out

    progress.update()
    out = capsys.readouterr().out
    assert "3/4 ports scanned" in out
    assert "75.0%" in out

    progress.finish()
    assert capsys.readouterr().out == "\n"

    progress.reset(10)
    assert progress.completed == 0
    assert progress.total == 10
    progress.update(5)
    assert "5/10 ports scanned" in capsys.readouterr().out


def test_determine_ports_explicit_range():
    args = SimpleNamespace(range="80,443,8000-8001", common=False, scan="tcp")
    ports, description, mode = scanner.determine_ports(args)
    assert ports == [80, 443, 8000, 8001]
    assert description == "custom (80,443,8000-8001)"
    assert mode == "custom"


def test_determine_ports_common_tcp_udp_and_both():
    tcp = SimpleNamespace(range=None, common=True, scan="tcp")
    udp = SimpleNamespace(range=None, common=True, scan="udp")
    both = SimpleNamespace(range=None, common=True, scan="both")

    tcp_ports, tcp_desc, _ = scanner.determine_ports(tcp)
    udp_ports, udp_desc, _ = scanner.determine_ports(udp)
    both_tcp_ports, both_tcp_desc, _ = scanner.determine_ports(both, "tcp")
    both_udp_ports, both_udp_desc, _ = scanner.determine_ports(both, "udp")
    default_both_ports, _, _ = scanner.determine_ports(both)

    assert tcp_ports == get_common_ports("tcp")
    assert udp_ports == get_common_ports("udp")
    assert len(tcp_ports) == 80
    assert len(udp_ports) == 12
    assert both_tcp_ports == tcp_ports
    assert both_udp_ports == udp_ports
    assert default_both_ports == tcp_ports
    assert tcp_desc == "common (80 ports)"
    assert udp_desc == "common (12 ports)"
    assert both_tcp_desc == "common (80 ports)"
    assert both_udp_desc == "common (12 ports)"


def test_determine_ports_full_range():
    args = SimpleNamespace(range=None, common=False, scan="tcp")
    ports, description, mode = scanner.determine_ports(args)
    assert len(ports) == 65535
    assert ports[0] == 1
    assert ports[-1] == 65535
    assert description == "all (1-65535)"
    assert mode == "full"
