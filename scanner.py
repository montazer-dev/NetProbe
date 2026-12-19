"""
NetProbe - CLI Entry Point
"""

import sys
import argparse
import asyncio


def determine_ports(args):
    """Determine which ports to scan from the parsed CLI arguments."""
    from ports.port_parser import parse_ports_arg
    from ports.services import get_common_ports

    if args.range is not None:
        ports = parse_ports_arg(args.range)
        return ports, f"custom ({args.range})", "custom"
    if args.common:
        if args.scan == "udp":
            ports = get_common_ports("udp")
        elif args.scan == "both":
            ports = sorted(
                set(get_common_ports("tcp")) | set(get_common_ports("udp"))
            )
        else:
            ports = get_common_ports("tcp")
        return ports, f"common ({len(ports)} ports)", "common"
    ports = list(range(1, 65536))
    return ports, "all (1-65535)", "full"


def main() -> None:
    """
    Main entry point. All imports are done here to avoid any
    potential conflicts with stdlib typing module.
    """
    from core.scanner_factory import scan_ports
    from core.udp_scanner import UDP_PROBES
    from ports.services import TCP_SERVICES, UDP_SERVICES
    from targets.resolver import resolve_target
    from targets.file_loader import load_targets_from_file
    from output.writer_factory import save_results, list_formats
    from utils.timer import ScanTimer

    def build_argparser() -> argparse.ArgumentParser:
        """Build and return the argument parser."""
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
            "-i", "--input-file",
            metavar="FILE",
            help="File containing targets (one per line).",
        )

        parser.add_argument(
            "-r", "--range",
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
            "-t", "--timeout",
            type=float,
            default=0.3,
            help="Connection timeout per port in seconds (default: 0.3).",
        )
        parser.add_argument(
            "-c", "--concurrency",
            type=int,
            default=500,
            help="Max concurrent connections (default: 500).",
        )
        parser.add_argument(
            "-b", "--banner",
            action="store_true",
            help="Grab banners from open TCP ports.",
        )
        parser.add_argument(
            "-f", "--format",
            choices=list_formats(),
            default="txt",
            help="Output format (default: txt).",
        )
        parser.add_argument(
            "-o", "--output",
            metavar="FILE",
            help="Output filename (default: auto-generated).",
        )
        parser.add_argument(
            "-q", "--quiet",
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

        return parser

    def list_common_ports():
        """Display the common ports database."""
        print("\nCommon TCP ports:\n")
        print(f"{'Port':<8} {'Service'}")
        print("-" * 30)
        for port, service in TCP_SERVICES.items():
            print(f"{port:<8} {service}")
        print(f"\nCommon UDP ports:\n")
        print(f"{'Port':<8} {'Service'}")
        print("-" * 30)
        for port, service in UDP_SERVICES.items():
            probe_mark = " *" if port in UDP_PROBES else ""
            print(f"{port:<8} {service}{probe_mark}")
        print(f"\n  * = Has built-in probe payload\n")

    def list_udp_probes():
        """Display ports that have custom UDP probe payloads."""
        print(f"\nBuilt-in UDP probes:\n")
        print(f"{'Port':<8} {'Service':<20} {'Probe Size'}")
        print("-" * 45)
        for port, probe in UDP_PROBES.items():
            service = UDP_SERVICES.get(port, "Unknown")
            print(f"{port:<8} {service:<20} {len(probe)} bytes")
        print()

    def scan_single_target(
        target: str,
        args: argparse.Namespace,
        timer: ScanTimer,
        scan_results: list,
    ) -> None:
        """Scan a single target and save results."""
        ip = resolve_target(target)
        print(f"\n[*] Target resolved: {target} -> {ip}")

        ports, ports_desc, mode = determine_ports(args)
        print(f"[*] Scan mode: {mode}")
        print(f"[*] Ports to scan: {len(ports)} port(s).")

        protocols = ["tcp", "udp"] if args.scan == "both" else [args.scan]

        for protocol in protocols:
            print(f"\n{'=' * 50}")
            print(f"[*] Starting {protocol.upper()} scan...")
            print(f"[*] Timeout: {args.timeout}s | Concurrency: {args.concurrency}")
            if protocol == "udp":
                print(f"[!] UDP scanning is unreliable. Open/filtered ports may be false positives.")
            print()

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

            print(f"\n[*] {protocol.upper()} scan complete. {len(open_ports)} open port(s) found.")

            # Stop the timer before writing the report so end time and duration
            # are recorded in the output files instead of "N/A".
            timer.stop()

            settings = {
                "protocol": protocol,
                "mode": mode,
                "ports_desc": ports_desc,
                "timeout": args.timeout,
                "concurrency": args.concurrency,
                "banner": args.banner if protocol == "tcp" else False,
            }

            output_filename = args.output
            if not output_filename:
                clean_target = target.replace(".", "_").replace("/", "_")
                output_filename = f"scan_{clean_target}_{protocol}"

            actual_file = save_results(
                target=target,
                ip=ip,
                open_ports=open_ports,
                total_scanned=len(ports),
                start_time=timer.start_time_str,
                end_time=timer.end_time_str,
                duration=timer.duration_str,
                settings=settings,
                fmt=args.format,
                filename=output_filename,
            )
            print(f"[+] Results saved to '{actual_file}'")

            scan_results.append({
                "target": target,
                "ip": ip,
                "protocol": protocol,
                "open_count": len(open_ports),
                "scanned": len(ports),
                "file": actual_file,
            })

            if open_ports and args.quiet:
                print("\nOpen ports:")
                for port, service, extra in open_ports:
                    extra_str = f" - {extra}" if extra else ""
                    print(f"  [OPEN] Port {port} - {service}{extra_str}")

    # ---- main logic ----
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

    scan_results = []
    for i, target in enumerate(targets, 1):
        if len(targets) > 1:
            print(f"\n{'#' * 50}")
            print(f"[*] Target {i}/{len(targets)}: {target}")
            print(f"{'#' * 50}")
        try:
            scan_single_target(target, args, timer, scan_results)
        except SystemExit:
            print(f"[!] Failed to scan: {target}. Continuing...")
            continue

    timer.stop()
    print(f"\n{'=' * 50}")
    print(f"[*] All scans completed.")
    print(f"[*] Start: {timer.start_time_str}")
    print(f"[*] End:   {timer.end_time_str}")
    print(f"[*] Duration: {timer.duration_str}")

    if len(scan_results) > 1:
        print(f"\n[*] Summary:")
        for sr in scan_results:
            print(
                f"  {sr['target']} ({sr['ip']}) [{sr['protocol'].upper()}] - "
                f"{sr['open_count']} open / {sr['scanned']} scanned -> {sr['file']}"
            )

    print("\n[*] Done.")


if __name__ == "__main__":
    main()