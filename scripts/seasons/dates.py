#!/usr/bin/env python3
"""Automatic seasonal date resolution using Asia/Kolkata (IST) dates."""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

DEFAULT_CONFIG = Path(__file__).resolve().parent.parent / "seasons.json"
IST_FALLBACK = timezone(timedelta(hours=5, minutes=30), name="IST")


def load_config(config_path: Path = DEFAULT_CONFIG) -> dict:
    return json.loads(config_path.read_text(encoding="utf-8"))


def get_today_for_tz(tz_name: str = "Asia/Kolkata") -> date:
    """Return today's local date in the configured timezone."""
    try:
        tz = ZoneInfo(tz_name)
    except ZoneInfoNotFoundError:
        if tz_name == "Asia/Kolkata":
            tz = IST_FALLBACK
        else:
            raise
    return datetime.now(tz).date()


def _in_mmdd_range(target: date, start_mmdd: str, end_mmdd: str) -> bool:
    """Check whether ``target`` lies within an inclusive MM-DD range (handles year wrap)."""
    sm, sd = (int(x) for x in start_mmdd.split("-"))
    em, ed = (int(x) for x in end_mmdd.split("-"))
    cur = (target.month, target.day)
    start = (sm, sd)
    end = (em, ed)
    if start <= end:
        return start <= cur <= end
    # Wraps across New Year (e.g. 12-15 -> 01-01)
    return cur >= start or cur <= end


def resolve_season(
    target: date | None = None,
    config_path: Path = DEFAULT_CONFIG,
) -> tuple[str, list[str]]:
    """Resolve the active season for ``target`` (defaults to today in IST).

    Returns ``(season_name, warnings)``. Missing year entries skip Holi/Diwali
    and emit a warning while fixed seasons (Christmas) keep working.
    """
    cfg = load_config(config_path)
    tz_name = cfg.get("timezone", "Asia/Kolkata")
    day = target if target is not None else get_today_for_tz(tz_name)
    warnings: list[str] = []

    year_key = str(day.year)
    year_entries = cfg.get("years", {}).get(year_key)
    if year_entries is None:
        warnings.append(
            f"No Holi/Diwali dates configured for year {year_key} in {config_path.name}; "
            "skipping Holi and Diwali (Christmas remains active)."
        )

    # Check fixed recurring seasons (e.g. Christmas Dec 15 - Jan 01)
    for season_name, bounds in cfg.get("fixed", {}).items():
        if _in_mmdd_range(day, bounds["start"], bounds["end"]):
            return season_name, warnings

    # Check year-specific lunar-calendar seasons (e.g. Holi, Diwali)
    if isinstance(year_entries, dict):
        for season_name, bounds in year_entries.items():
            start_d = date.fromisoformat(bounds["start"])
            end_d = date.fromisoformat(bounds["end"])
            if start_d <= day <= end_d:
                return season_name, warnings

    return "none", warnings


def emit_warnings(warnings: list[str]) -> None:
    is_gha = os.environ.get("GITHUB_ACTIONS", "").lower() == "true"
    for msg in warnings:
        if is_gha:
            print(f"::warning::{msg}", file=sys.stderr)
        else:
            print(f"WARNING: {msg}", file=sys.stderr)


def main() -> None:
    parser = argparse.ArgumentParser(description="Resolve active README season for a date.")
    parser.add_argument("--date", help="ISO date YYYY-MM-DD (defaults to today in Asia/Kolkata).")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG, help="Path to seasons.json.")
    parser.add_argument("--format", choices=("name", "json"), default="name")
    args = parser.parse_args()

    cfg = load_config(args.config)
    day = date.fromisoformat(args.date) if args.date else get_today_for_tz(cfg.get("timezone", "Asia/Kolkata"))
    season, warnings = resolve_season(day, args.config)
    emit_warnings(warnings)

    if args.format == "json":
        print(json.dumps({"date": day.isoformat(), "year": day.year, "season": season, "warnings": warnings}))
    else:
        print(season)


if __name__ == "__main__":
    main()
