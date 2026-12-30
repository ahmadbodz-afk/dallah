"""A simple brew log: one JSON object per line on disk.

Entries are appended to ``~/.dallah/brews.jsonl`` by default, so the
log stays a plain-text file you can read, grep, back up, or delete.
Pass ``path=`` to any function to use a different file (handy for
tests, or for keeping one log per bag of beans).
"""

from __future__ import annotations

import csv
import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import TextIO

DEFAULT_LOG_PATH = Path.home() / ".dallah" / "brews.jsonl"

CSV_FIELDS = ["timestamp", "method", "dose_g", "water_ml", "ratio", "rating", "notes"]


@dataclass(frozen=True)
class BrewLogEntry:
    timestamp: str
    method: str
    dose_g: float | None = None
    water_ml: float | None = None
    ratio: float | None = None
    rating: float | None = None
    notes: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


def _resolve(path: str | Path | None) -> Path:
    return Path(path).expanduser() if path is not None else DEFAULT_LOG_PATH


def _positive_or_none(name: str, value: float | None) -> float | None:
    if value is None:
        return None
    if value <= 0:
        raise ValueError(f"{name} must be greater than zero")
    return float(value)


def add_entry(
    method: str,
    *,
    dose_g: float | None = None,
    water_ml: float | None = None,
    rating: float | None = None,
    notes: str = "",
    path: str | Path | None = None,
    timestamp: str | None = None,
) -> BrewLogEntry:
    """Append one brew to the log and return the stored entry.

    ``method`` is free text (``v60``, ``espresso``, ``qahwa`` ...).
    When both ``dose_g`` and ``water_ml`` are given, the water-to-dose
    ``ratio`` is computed and stored. ``rating`` is 1-5.
    """
    name = method.strip().lower()
    if not name:
        raise ValueError("method must not be empty")
    dose = _positive_or_none("dose_g", dose_g)
    water = _positive_or_none("water_ml", water_ml)
    if rating is not None and not 1 <= rating <= 5:
        raise ValueError("rating must be between 1 and 5")

    entry = BrewLogEntry(
        timestamp=timestamp or datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
        method=name,
        dose_g=dose,
        water_ml=water,
        ratio=round(water / dose, 2) if dose is not None and water is not None else None,
        rating=float(rating) if rating is not None else None,
        notes=notes.strip(),
    )
    log_path = _resolve(path)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry.to_dict(), ensure_ascii=False) + "\n")
    return entry


def _entry_from(raw: object) -> BrewLogEntry | None:
    if not isinstance(raw, dict) or not raw.get("method"):
        return None
    try:
        return BrewLogEntry(
            timestamp=str(raw.get("timestamp", "")),
            method=str(raw["method"]),
            dose_g=float(raw["dose_g"]) if raw.get("dose_g") is not None else None,
            water_ml=float(raw["water_ml"]) if raw.get("water_ml") is not None else None,
            ratio=float(raw["ratio"]) if raw.get("ratio") is not None else None,
            rating=float(raw["rating"]) if raw.get("rating") is not None else None,
            notes=str(raw.get("notes", "")),
        )
    except (TypeError, ValueError):
        return None


def list_entries(
    limit: int | None = None,
    *,
    method: str | None = None,
    path: str | Path | None = None,
) -> list[BrewLogEntry]:
    """Return logged brews in the order they were recorded.

    ``method`` filters by brew method (case-insensitive) and ``limit``
    keeps only the most recent entries. A missing log file reads as
    empty, and corrupt lines are skipped rather than raising.
    """
    if limit is not None and limit < 0:
        raise ValueError("limit must not be negative")
    log_path = _resolve(path)
    if not log_path.exists():
        return []
    entries = []
    for line in log_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            entry = _entry_from(json.loads(line))
        except json.JSONDecodeError:
            continue
        if entry is not None:
            entries.append(entry)
    if method is not None:
        wanted = method.strip().lower()
        entries = [entry for entry in entries if entry.method.lower() == wanted]
    if limit is not None:
        entries = entries[-limit:] if limit else []
    return entries


def stats(*, path: str | Path | None = None) -> dict:
    """Summarise the log: count, average rating, counts by method, best brew."""
    entries = list_entries(path=path)
    rated = [entry for entry in entries if entry.rating is not None]
    by_method: dict[str, int] = {}
    for entry in entries:
        by_method[entry.method] = by_method.get(entry.method, 0) + 1
    best = max(rated, key=lambda entry: entry.rating or 0) if rated else None
    return {
        "count": len(entries),
        "average_rating": round(sum(e.rating or 0 for e in rated) / len(rated), 2) if rated else None,
        "by_method": dict(sorted(by_method.items(), key=lambda item: (-item[1], item[0]))),
        "best": best.to_dict() if best is not None else None,
    }


def export_csv(
    destination: str | Path | TextIO,
    *,
    path: str | Path | None = None,
) -> int:
    """Write the whole log as CSV to a path or text stream; return the row count."""
    entries = list_entries(path=path)
    if hasattr(destination, "write"):
        return _write_csv(destination, entries)  # type: ignore[arg-type]
    with Path(destination).expanduser().open("w", encoding="utf-8", newline="") as handle:
        return _write_csv(handle, entries)


def _write_csv(handle: TextIO, entries: list[BrewLogEntry]) -> int:
    writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
    writer.writeheader()
    for entry in entries:
        row = entry.to_dict()
        writer.writerow({field: "" if row[field] is None else row[field] for field in CSV_FIELDS})
    return len(entries)
