from utils.sanitize import sanitize_text


class TXTWriter:
    @staticmethod
    def write(target, ip, open_ports, total_scanned, start_time, end_time, duration, settings, filename):
        with open(filename, "w", encoding="utf-8") as f:
            f.write("=" * 60 + "\n")
            f.write("          SIMPLE PORT SCANNER RESULTS\n")
            f.write("=" * 60 + "\n\n")
            f.write(f"  Target         : {sanitize_text(str(target))}\n")
            f.write(f"  Resolved IP    : {sanitize_text(str(ip))}\n")
            f.write(f"  Total scanned  : {total_scanned}\n")
            f.write(f"  Scan started   : {sanitize_text(str(start_time))}\n")
            f.write(f"  Scan ended     : {sanitize_text(str(end_time))}\n")
            f.write(f"  Duration       : {sanitize_text(str(duration))}\n")
            f.write("-" * 60 + "\n\n")
            if open_ports:
                f.write("Open ports:\n\n")
                for port, service, extra in open_ports:
                    line = f"  [OPEN] Port {port} - {sanitize_text(str(service))}"
                    if extra:
                        line += f" ({sanitize_text(str(extra))})"
                    f.write(line + "\n")
            else:
                f.write("No open ports found.\n")
            f.write("\n" + "=" * 60 + "\n")
