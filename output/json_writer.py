import json


class JSONWriter:
    @staticmethod
    def write(target, ip, open_ports, total_scanned, start_time, end_time, duration, settings, filename):
        result = {
            "target": target,
            "ip": ip,
            "total_scanned": total_scanned,
            "start_time": start_time,
            "end_time": end_time,
            "duration": duration,
            "open_ports": [
                {"port": p, "service": s, "extra": e}
                for p, s, e in open_ports
            ],
        }
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
