"""Progress display utilities."""
import sys
from typing import Optional

class ProgressTracker:
    def __init__(self, total: int, label: str = "ports"):
        self.total = total
        self.label = label
        self.completed = 0

    def update(self, increment: int = 1) -> None:
        self.completed += increment
        pct = (self.completed / self.total) * 100
        sys.stdout.write(f"\r[*] Progress: {self.completed}/{self.total} {self.label} scanned ({pct:.1f}%)")
        sys.stdout.flush()

    def finish(self) -> None:
        print()

    def reset(self, total: Optional[int] = None) -> None:
        self.completed = 0
        if total is not None:
            self.total = total
