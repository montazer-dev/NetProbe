"""Timing utilities."""
from datetime import datetime


class ScanTimer:
    def __init__(self):
        self._start = None
        self._end = None

    def start(self) -> datetime:
        self._start = datetime.now()
        return self._start

    def stop(self) -> datetime:
        self._end = datetime.now()
        return self._end

    @property
    def start_time_str(self) -> str:
        if self._start is None:
            return "N/A"
        return self._start.strftime("%Y-%m-%d %H:%M:%S")

    @property
    def end_time_str(self) -> str:
        if self._end is None:
            return "N/A"
        return self._end.strftime("%Y-%m-%d %H:%M:%S")

    @property
    def duration_str(self) -> str:
        if self._start is None or self._end is None:
            return "N/A"
        return str(self._end - self._start)
