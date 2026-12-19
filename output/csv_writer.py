import csv

from utils.sanitize import sanitize_csv_cell


class CSVWriter:
    @staticmethod
    def write(target, ip, open_ports, total_scanned, start_time, end_time, duration, settings, filename):
        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["port", "service", "extra"])
            for port, service, extra in open_ports:
                writer.writerow(
                    [port, sanitize_csv_cell(service), sanitize_csv_cell(extra)]
                )
