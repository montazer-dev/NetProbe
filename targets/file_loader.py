"""Load scan targets from a text file."""
import sys
from typing import List

def load_targets_from_file(filepath: str) -> List[str]:
    targets = []
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                raw = line.strip()
                if not raw or raw.startswith("#"):
                    continue
                targets.append(raw)
    except FileNotFoundError:
        print(f"[ERROR] File not found: {filepath}")
        sys.exit(1)
    except IOError as e:
        print(f"[ERROR] Could not read file {filepath}: {e}")
        sys.exit(1)
    if not targets:
        print(f"[ERROR] No valid targets found in: {filepath}")
        sys.exit(1)
    return targets
