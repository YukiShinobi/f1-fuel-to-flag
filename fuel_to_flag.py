"""How much fuel must the driver save on the remaining green laps?"""

import argparse
import csv
import json
import math
import sys
from pathlib import Path

FIELDS = {'lap': 'lap', 'fuel_kg': 'nonneg', 'reserve_kg': 'nonneg', 'burn_kg': 'nonneg', 'can_save': 'flag'}


def parse(field, value, kind):
    if value is None or not value.strip():
        raise ValueError(f"missing {field}")
    value = value.strip()
    if kind == "id":
        return value
    if kind == "flag":
        if value not in ("0", "1"):
            raise ValueError(f"{field} must be 0 or 1")
        return int(value)
    if kind == "lap":
        number = int(value)
        if number < 1:
            raise ValueError(f"{field} must be a positive integer")
        return number
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f"{field} must be finite")
    if kind == "pos" and number <= 0:
        raise ValueError(f"{field} must be positive")
    if kind in ("nonneg", "pct") and number < 0:
        raise ValueError(f"{field} cannot be negative")
    if kind == "pct" and number > 100:
        raise ValueError(f"{field} must be at most 100")
    return number


def read_rows(stream):
    reader = csv.DictReader(stream, strict=True)
    header = reader.fieldnames or []
    if len(header) != len(set(header)) or not FIELDS.keys() <= set(header):
        raise ValueError("expected unique columns including " + ", ".join(FIELDS))
    rows = []
    for raw in reader:
        if None in raw or None in raw.values():
            raise ValueError(f"row {reader.line_num} has the wrong column count")
        try:
            rows.append({key: parse(key, raw[key], kind) for key, kind in FIELDS.items()})
        except ValueError as error:
            raise ValueError(f"row {reader.line_num} - {error}") from error
    if not rows:
        raise ValueError("no data rows")
    return rows


def analyse(rows):
    settings = {(r["fuel_kg"], r["reserve_kg"]) for r in rows}
    if len(settings) != 1 or any(r["lap"] != rows[0]["lap"] + i for i, r in enumerate(rows)):
        raise ValueError("use one fuel budget and consecutive laps")
    fuel, reserve = settings.pop()
    end = fuel - sum(r["burn_kg"] for r in rows)
    short = max(0, round(reserve - end, 9))
    flex = sum(r["burn_kg"] for r in rows if r["can_save"])
    possible = short <= round(flex, 9)
    pct = 100 * short / flex if flex else 0
    return {"forecast_finish_kg": round(end, 5), "saving_needed_kg": short,
            "flexible_burn_reduction_pct": round(pct, 4) if possible else None,
            "within_budget_after_saving": possible}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", nargs="?", type=Path,
                        default=Path(__file__).with_name("example.csv"))
    args = parser.parse_args()
    try:
        with args.csv_file.open(encoding="utf-8-sig", newline="") as source:
            result = analyse(read_rows(source))
        print(json.dumps(result, indent=2, allow_nan=False))
    except (ValueError, OSError, csv.Error, ArithmeticError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
