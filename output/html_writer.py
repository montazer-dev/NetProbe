class HTMLWriter:
    @staticmethod
    def write(target, ip, open_ports, total_scanned, start_time, end_time, duration, settings, filename):
        html = f"""<!DOCTYPE html>
<html>
<head><title>Port Scan: {target}</title></head>
<body>
<h1>Port Scan Results</h1>
<p>Target: {target} ({ip})</p>
<p>Scanned: {total_scanned} ports</p>
<p>Duration: {duration}</p>
<h2>Open Ports</h2>
<ul>
"""
        for port, service, extra in open_ports:
            html += f"<li>Port {port} - {service}"
            if extra:
                html += f" ({extra})"
            html += "</li>\n"
        
        html += """</ul>
</body>
</html>"""
        
        with open(filename, "w", encoding="utf-8") as f:
            f.write(html)