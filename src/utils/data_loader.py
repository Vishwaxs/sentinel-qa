"""Test-data loaders for data-driven testing.

Externalising fixtures into ``testdata/*.csv`` / ``*.json`` lets the same test logic run
over many input rows (and lets non-engineers extend coverage by editing a CSV) without
touching Python — the essence of data-driven testing.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

_TESTDATA_DIR = Path(__file__).resolve().parents[2] / "testdata"


def _resolve(filename: str) -> Path:
    path = Path(filename)
    if not path.is_absolute():
        path = _TESTDATA_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Test-data file not found: {path}")
    return path


def load_json(filename: str) -> Any:
    """Load a JSON test-data file from ``testdata/`` (or an absolute path)."""
    return json.loads(_resolve(filename).read_text(encoding="utf-8"))


def load_csv_rows(filename: str) -> list[dict[str, str]]:
    """Load a CSV test-data file as a list of ``{column: value}`` dicts."""
    with _resolve(filename).open(newline="", encoding="utf-8") as handle:
        return [dict(row) for row in csv.DictReader(handle)]
