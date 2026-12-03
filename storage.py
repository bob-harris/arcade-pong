"""Local record of the longest rally. Validated JSON with atomic writes."""
from __future__ import annotations

import json
import os
from pathlib import Path

BEST_FILE = Path(__file__).resolve().with_name("best_score.json")


def load_best_rally(path: Path = BEST_FILE) -> int:
    """Return the saved record, or 0 if the file is missing or damaged."""
    path = Path(path)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return 0
    value = data.get("best_rally") if isinstance(data, dict) else None
    valid = (isinstance(value, int) and not isinstance(value, bool)
             and value >= 0)
    return value if valid else 0


def save_best_rally(value: int, path: Path = BEST_FILE) -> None:
    """Save the record without leaving a half-written file behind."""
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise ValueError("best_rally must be a non-negative integer.")
    path = Path(path)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(
        json.dumps({"best_rally": value}, indent=2) + "\n", encoding="utf-8"
    )
    os.replace(temporary, path)
