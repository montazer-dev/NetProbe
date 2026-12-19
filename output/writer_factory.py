from .csv_writer import CSVWriter
from .html_writer import HTMLWriter
from .json_writer import JSONWriter
from .txt_writer import TXTWriter

WRITERS = {
    "txt": TXTWriter,
    "json": JSONWriter,
    "csv": CSVWriter,
    "html": HTMLWriter,
}


def list_formats():
    return sorted(WRITERS.keys())


def save_results(
    target,
    ip,
    open_ports,
    total_scanned,
    start_time,
    end_time,
    duration,
    settings,
    fmt="txt",
    filename="scan_result",
):
    if fmt not in WRITERS:
        fmt = "txt"

    if not filename.endswith(f".{fmt}"):
        filename = f"{filename}.{fmt}"

    writer_class = WRITERS[fmt]
    writer_class.write(
        target,
        ip,
        open_ports,
        total_scanned,
        start_time,
        end_time,
        duration,
        settings,
        filename,
    )
    return filename
