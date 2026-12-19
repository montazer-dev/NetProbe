"""Self-contained dark-theme HTML report writer."""

import html

from utils.sanitize import sanitize_text


class HTMLWriter:
    @staticmethod
    def write(target, ip, open_ports, total_scanned, start_time, end_time, duration, settings, filename):
        def clean(value) -> str:
            return html.escape(sanitize_text(str(value)))

        protocol = ""
        if isinstance(settings, dict):
            protocol = str(settings.get("protocol", "") or "")
        scan_label = f"{protocol.upper()} scan" if protocol else "Port scan"

        rows = []
        for port, service, extra in open_ports:
            if extra:
                details = f"<code>{clean(extra)}</code>"
            else:
                details = '<span class="muted">No banner</span>'
            rows.append(
                "<tr>"
                f'<td class="port"><span class="dot"></span>{clean(port)}</td>'
                f"<td>{clean(service)}</td>"
                f"<td>{details}</td>"
                "</tr>"
            )

        if rows:
            table_body = "\n".join(rows)
        else:
            table_body = (
                '<tr><td colspan="3" class="empty">'
                "No open ports found."
                "</td></tr>"
            )

        open_count = len(open_ports)
        page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>NetProbe — Port Scan: {clean(target)}</title>
<style>
  :root {{
    --bg: #070d15;
    --panel: #0d1622;
    --panel-2: #111c2b;
    --border: #1e2d40;
    --text: #e6edf3;
    --muted: #8b9bb0;
    --accent: #2dd4bf;
    --accent-2: #38bdf8;
    --open: #22c55e;
    --warn: #fbbf24;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background: radial-gradient(circle at 20% 0%, #0f2233 0%, var(--bg) 55%);
    color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    line-height: 1.5;
    min-height: 100vh;
  }}
  .wrap {{ max-width: 980px; margin: 0 auto; padding: 40px 20px 56px; }}
  header {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 16px; margin-bottom: 28px; }}
  .brand {{ display: flex; align-items: center; gap: 14px; }}
  .logo {{
    width: 46px; height: 46px; border-radius: 12px;
    display: grid; place-items: center;
    background: linear-gradient(135deg, var(--accent), var(--accent-2));
    color: #04121a; font-weight: 800; font-family: Consolas, "Courier New", monospace;
  }}
  h1 {{ font-size: 26px; margin: 0; letter-spacing: -0.2px; }}
  .subtitle {{ color: var(--muted); font-size: 13px; margin: 2px 0 0; }}
  .pill {{
    display: inline-flex; align-items: center; gap: 8px;
    border: 1px solid var(--border); border-radius: 999px;
    padding: 7px 14px; font-size: 12px; color: var(--accent);
    background: rgba(45, 212, 191, 0.08); font-family: Consolas, "Courier New", monospace;
  }}
  .pill::before {{ content: ""; width: 8px; height: 8px; border-radius: 50%; background: var(--accent); }}
  .cards {{
    display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 12px; margin-bottom: 22px;
  }}
  .card {{
    background: linear-gradient(180deg, var(--panel-2), var(--panel));
    border: 1px solid var(--border); border-radius: 14px; padding: 14px 16px;
  }}
  .card .label {{ color: var(--muted); font-size: 11px; text-transform: uppercase; letter-spacing: 0.8px; }}
  .card .value {{ font-size: 18px; font-weight: 650; margin-top: 4px; word-break: break-all; }}
  .card .value.open {{ color: var(--warn); }}
  .panel {{
    background: var(--panel); border: 1px solid var(--border);
    border-radius: 16px; overflow: hidden;
  }}
  .panel-head {{
    display: flex; justify-content: space-between; align-items: center; gap: 12px;
    padding: 16px 20px; border-bottom: 1px solid var(--border);
  }}
  .panel-head h2 {{ font-size: 16px; margin: 0; }}
  .panel-head span {{ color: var(--muted); font-size: 13px; }}
  .table-scroll {{ overflow-x: auto; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
  th {{
    text-align: left; color: var(--muted); font-size: 11px; text-transform: uppercase;
    letter-spacing: 0.8px; padding: 12px 20px; border-bottom: 1px solid var(--border);
    white-space: nowrap;
  }}
  td {{ padding: 12px 20px; border-bottom: 1px solid rgba(30, 45, 64, 0.65); vertical-align: top; }}
  tr:last-child td {{ border-bottom: none; }}
  td.port {{ font-family: Consolas, "Courier New", monospace; font-weight: 700; white-space: nowrap; }}
  .dot {{
    display: inline-block; width: 8px; height: 8px; border-radius: 50%;
    background: var(--open); margin-right: 9px; box-shadow: 0 0 10px rgba(34, 197, 94, 0.7);
  }}
  code {{
    font-family: Consolas, "Courier New", monospace; font-size: 12.5px;
    color: #bfe9e3; background: rgba(45, 212, 191, 0.07);
    border: 1px solid rgba(45, 212, 191, 0.15); border-radius: 6px;
    padding: 2px 7px; white-space: pre-wrap; word-break: break-word;
  }}
  .muted {{ color: var(--muted); }}
  .empty {{ text-align: center; color: var(--muted); padding: 34px 20px; }}
  footer {{
    display: flex; flex-wrap: wrap; justify-content: space-between; gap: 8px;
    color: var(--muted); font-size: 12px; margin-top: 18px;
  }}
  footer code {{ background: none; border: none; padding: 0; color: var(--accent); font-size: 12px; }}
  @media print {{
    body {{ background: #fff; color: #111; }}
    .wrap {{ max-width: none; padding: 0; }}
    .card, .panel {{ background: #fff; border-color: #ccc; }}
    .pill {{ color: #111; background: none; border-color: #999; }}
    .card .label, .subtitle, th, .muted, footer {{ color: #444; }}
    code {{ color: #111; background: #f3f3f3; border-color: #ddd; }}
    .card .value.open {{ color: #111; }}
    .dot {{ box-shadow: none; }}
    footer code {{ color: #111; }}
  }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div class="brand">
      <div class="logo">&gt;_</div>
      <div>
        <h1>NetProbe — Port Scan Report</h1>
        <p class="subtitle">Async TCP/UDP Port Scanner · pure Python · zero dependencies</p>
      </div>
    </div>
    <div class="pill">{clean(scan_label)}</div>
  </header>

  <section class="cards">
    <div class="card"><div class="label">Target</div><div class="value">{clean(target)}</div></div>
    <div class="card"><div class="label">Resolved IP</div><div class="value">{clean(ip)}</div></div>
    <div class="card"><div class="label">Ports scanned</div><div class="value">{clean(total_scanned)}</div></div>
    <div class="card"><div class="label">Open ports</div><div class="value open">{clean(open_count)}</div></div>
    <div class="card"><div class="label">Duration</div><div class="value">{clean(duration)}</div></div>
    <div class="card"><div class="label">Started</div><div class="value">{clean(start_time)}</div></div>
  </section>

  <section class="panel">
    <div class="panel-head">
      <h2>Open Ports</h2>
      <span>{clean(scan_label)} · ended {clean(end_time)}</span>
    </div>
    <div class="table-scroll">
      <table>
        <thead>
          <tr><th>Port</th><th>Service</th><th>Banner / Details</th></tr>
        </thead>
        <tbody>
{table_body}
        </tbody>
      </table>
    </div>
  </section>

  <footer>
    <span>Generated by NetProbe</span>
    <span><code>github.com/montazer-dev/NetProbe</code></span>
  </footer>
</div>
</body>
</html>
"""
        with open(filename, "w", encoding="utf-8") as f:
            f.write(page)
