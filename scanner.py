"""NetProbe - CLI Entry Point."""

import argparse
import asyncio
import os
import sys

__version__ = "1.0.0"


def determine_ports(args, protocol: str | None = None):
    """Determine which ports to scan for a protocol."""
    from ports.port_parser import parse_ports_arg
    from ports.services import get_common_ports

    proto = (protocol or ("udp" if args.scan == "udp" else "tcp")).lower()
    if proto not in ("tcp", "udp"):
        proto = "tcp"

    if args.range is not None:
        return parse_ports_arg(args.range), f"custom ({args.range})", "custom"
    if args.common:
        ports = get_common_ports(proto)
        return ports, f"common ({len(ports)} ports)", "common"
    return list(range(1, 65536)), "all (1-65535)", "full"


def build_argparser() -> argparse.ArgumentParser:
    """Build and return the argument parser."""
    from output.writer_factory import list_formats

    parser = argparse.ArgumentParser(
        description="Ultra-fast async port scanner with service detection.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"""
Examples:
  python scanner.py test.com                         # Full TCP scan
  python scanner.py test.com --common                  # Common TCP ports only
  python scanner.py test.com --banner                  # With banner grabbing
  python scanner.py 192.168.1.1 -r 1-1024            # Specific range
  python scanner.py target.com --scan udp            # UDP scan
  python scanner.py target.com --scan both           # TCP + UDP
  python scanner.py target.com -f json               # JSON output
  python scanner.py target.com -f html               # HTML output
  python scanner.py -i targets.txt -f csv            # Multiple targets
  python scanner.py target.com -t 0.2 -c 1000 -q     # Aggressive + quiet

Output formats: {', '.join(list_formats())}
            """,
    )

    target_group = parser.add_mutually_exclusive_group()
    target_group.add_argument(
        "target",
        nargs="?",
        help="Target IP address or hostname.",
    )
    target_group.add_argument(
        "-i",
        "--input-file",
        metavar="FILE",
        help="File containing targets (one per line).",
    )

    parser.add_argument(
        "-r",
        "--range",
        default=None,
        metavar="PORTS",
        help="Port range. Formats: 80, 1-1024, 22,80,443,8000-8100.",
    )
    parser.add_argument(
        "--common",
        action="store_true",
        help="Scan only well-known ports.",
    )
    parser.add_argument(
        "--scan",
        choices=["tcp", "udp", "both"],
        default="tcp",
        help="Scan protocol: tcp, udp, or both (default: tcp).",
    )
    parser.add_argument(
        "-t",
        "--timeout",
        type=float,
        default=0.3,
        help="Connection/read timeout per port in seconds (default: 0.3).",
    )
    parser.add_argument(
        "-c",
        "--concurrency",
        type=int,
        default=500,
        help="Max concurrent connections (default: 500).",
    )
    parser.add_argument(
        "-b",
        "--banner",
        action="store_true",
        help="Grab banners from open TCP ports.",
    )
    parser.add_argument(
        "-f",
        "--format",
        choices=list_formats(),
        default="txt",
        help="Output format (default: txt).",
    )
    parser.add_argument(
        "-o",
        "--output",
        metavar="FILE",
        help="Output filename (default: auto-generated).",
    )
    parser.add_argument(
        "-q",
        "--quiet",
        action="store_true",
        help="Suppress real-time port output, show only summary.",
    )
    parser.add_argument(
        "--list-common",
        action="store_true",
        help="List all common ports and exit.",
    )
    parser.add_argument(
        "--udp-probes",
        action="store_true",
        help="List ports with built-in UDP probes and exit.",
    )
    parser.add_argument(
        "-V",
        "--version",
        action="version",
        version=f"NetProbe {__version__}",
    )

    return parser


def list_common_ports() -> None:
    """Display the common ports database."""
    from core.udp_scanner import UDP_PROBES
    from ports.services import TCP_SERVICES, UDP_SERVICES

    print("\nCommon TCP ports:\n")
    print(f"{'Port':<8} {'Service'}")
    print("-" * 30)
    for port, service in TCP_SERVICES.items():
        print(f"{port:<8} {service}")
    print("\nCommon UDP ports:\n")
    print(f"{'Port':<8} {'Service'}")
    print("-" * 30)
    for port, service in UDP_SERVICES.items():
        probe_mark = " *" if port in UDP_PROBES else ""
        print(f"{port:<8} {service}{probe_mark}")
    print("\n  * = Has built-in probe payload\n")


def list_udp_probes() -> None:
    """Display ports that have custom UDP probe payloads."""
    from core.udp_scanner import UDP_PROBES
    from ports.services import UDP_SERVICES

    print("\nBuilt-in UDP probes:\n")
    print(f"{'Port':<8} {'Service':<20} {'Probe Size'}")
    print("-" * 45)
    for port, probe in UDP_PROBES.items():
        service = UDP_SERVICES.get(port, "Unknown")
        print(f"{port:<8} {service:<20} {len(probe)} bytes")
    print()


def scan_single_target(target: str, args: argparse.Namespace, scan_results: list) -> None:
    """Scan a single target and save one report per protocol."""
    from core.scanner_factory import scan_ports
    from output.writer_factory import save_results
    from targets.resolver import resolve_target
    from utils.timer import ScanTimer

    ip = resolve_target(target)
    print(f"\n[*] Target resolved: {target} -> {ip}")

    protocols = ["tcp", "udp"] if args.scan == "both" else [args.scan]
    plan = {protocol: determine_ports(args, protocol) for protocol in protocols}

    print(f"[*] Scan mode: {plan[protocols[0]][2]}")
    if len(protocols) > 1:
        print(
            f"[*] Ports to scan: {len(plan['tcp'][0])} TCP + "
            f"{len(plan['udp'][0])} UDP port(s)."
        )
    else:
        print(f"[*] Ports to scan: {len(plan[protocols[0]][0])} port(s).")

    for protocol in protocols:
        ports, ports_desc, _ = plan[protocol]
        print(f"\n{'=' * 50}")
        print(f"[*] Starting {protocol.upper()} scan...")
        print(f"[*] Timeout: {args.timeout}s | Concurrency: {args.concurrency}")
        if protocol == "udp":
            print("[!] UDP scanning is unreliable. Open/filtered ports may be false positives.")
        print()

        protocol_timer = ScanTimer()
        protocol_timer.start()
        open_ports = asyncio.run(
            scan_ports(
                ip=ip,
                ports=ports,
                protocol=protocol,
                timeout=args.timeout,
                concurrency=args.concurrency,
                banner=args.banner if protocol == "tcp" else False,
                quiet=args.quiet,
            )
        )
        protocol_timer.stop()

        print(f"\n[*] {protocol.upper()} scan complete. {len(open_ports)} open port(s) found.")

        settings = {
            "protocol": protocol,
            "mode": plan[protocol][2],
            "ports_desc": ports_desc,
            "timeout": args.timeout,
            "concurrency": args.concurrency,
            "banner": args.banner if protocol == "tcp" else False,
        }

        output_filename = args.output
        if not output_filename:
            clean_target = target.replace(".", "_").replace("/", "_")
            output_filename = f"scan_{clean_target}_{protocol}"
        elif len(protocols) > 1:
            # With --scan both and -o, keep one file per protocol instead of
            # letting the second report overwrite the first.
            stem, extension = os.path.splitext(output_filename)
            output_filename = f"{stem}_{protocol}{extension}"

        actual_file = save_results(
            target=target,
            ip=ip,
            open_ports=open_ports,
            total_scanned=len(ports),
            start_time=protocol_timer.start_time_str,
            end_time=protocol_timer.end_time_str,
            duration=protocol_timer.duration_str,
            settings=settings,
            fmt=args.format,
            filename=output_filename,
        )
        print(f"[+] Results saved to '{actual_file}'")

        scan_results.append(
            {
                "target": target,
                "ip": ip,
                "protocol": protocol,
                "open_count": len(open_ports),
                "scanned": len(ports),
                "file": actual_file,
            }
        )

        if open_ports and args.quiet:
            print("\nOpen ports:")
            for port, service, extra in open_ports:
                extra_str = f" - {extra}" if extra else ""
                print(f"  [OPEN] Port {port} - {service}{extra_str}")


def main() -> None:
    """Main entry point."""
    from targets.file_loader import load_targets_from_file
    from utils.timer import ScanTimer

    args = build_argparser().parse_args()

    if args.list_common:
        list_common_ports()
        return

    if args.udp_probes:
        list_udp_probes()
        return

    if args.banner and args.scan == "udp":
        print("[ERROR] Banner grabbing is only supported for TCP scans.")
        sys.exit(1)
    if args.banner and args.scan == "both":
        print("[!] Banner grabbing will only apply to TCP scan, not UDP.")

    if args.concurrency < 1:
        print("[ERROR] Concurrency must be at least 1.")
        sys.exit(1)
    if args.timeout <= 0:
        print("[ERROR] Timeout must be positive.")
        sys.exit(1)

    if args.input_file:
        targets = load_targets_from_file(args.input_file)
        print(f"[*] Loaded {len(targets)} target(s) from '{args.input_file}'")
    elif args.target:
        targets = [args.target]
    else:
        target_input = input("Enter target IP or hostname: ").strip()
        if not target_input:
            print("[ERROR] No target provided.")
            sys.exit(1)
        targets = [target_input]

    timer = ScanTimer()
    timer.start()
    print(f"[*] Scan started at: {timer.start_time_str}")

    scan_results: list[dict] = []
    for index, target in enumerate(targets, 1):
        if len(targets) > 1:
            print(f"\n{'#' * 50}")
            print(f"[*] Target {index}/{len(targets)}: {target}")
            print(f"{'#' * 50}")
        try:
            scan_single_target(target, args, scan_results)
        except SystemExit:
            print(f"[!] Failed to scan: {target}. Continuing...")
            continue

    timer.stop()
    print(f"\n{'=' * 50}")
    print("[*] All scans completed.")
    print(f"[*] Start: {timer.start_time_str}")
    print(f"[*] End:   {timer.end_time_str}")
    print(f"[*] Duration: {timer.duration_str}")

    if len(scan_results) > 1:
        print("\n[*] Summary:")
        for result in scan_results:
            print(
                f"  {result['target']} ({result['ip']}) [{result['protocol'].upper()}] - "
                f"{result['open_count']} open / {result['scanned']} scanned -> {result['file']}"
            )

    print("\n[*] Done.")


if __name__ == "__main__":
    main()
