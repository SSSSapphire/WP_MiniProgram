#!/usr/bin/env python3
"""Build WP China national-record candidates from an OpenPowerlifting CSV.

This script is the data-quality boundary for the launch sync. It does not write
the mini-program data directly: it emits a staging JSON file that a CloudBase
function validates and publishes atomically.

National-record rules (effective 2026):
  1. Only results on/after 2019-08-22 (WP's 2019 FIBO meet) are eligible.
  2. A Chinese athlete is eligible at any location.
  3. A non-Chinese athlete is eligible only at a WP China regional/venue meet
     in China. International events (FIBO, Asia Pacific, Summit, World
     Championships) do not produce a China national record for foreign lifters.

OPL's country column is not perfect. Rows with an unknown country are kept in
the staging output with `nationality_known: false`, so an admin can review them
before publishing.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

OPL_URL = "https://openpowerlifting.gitlab.io/opl-csv/files/openpowerlifting-latest.zip"
OPL_CSV_NAME = "openpowerlifting.csv"
CUTOFF = "2019-08-22"
WP_FEDERATIONS = {"WP", "WP-CHINA", "WP CHINA"}
REGIONAL_MEET_RE = re.compile(
    r"(馆赛|公开赛|力量举赛|新人赛|校际赛|分站赛|地区赛|regional|open|novice|gym)",
    re.I,
)
INTERNATIONAL_MEET_RE = re.compile(
    r"(FIBO|Asia\s*Pacific|World\s*Championship|World\s*Open|Summit|International|"
    r"Asian\s*Championship|National\s*Championship|洲际|亚太|世界锦标赛|全国锦标赛)",
    re.I,
)
METRICS = ("squat", "bench", "deadlift", "total")
CSV_COLUMNS = {
    "name": "Name",
    "sex": "Sex",
    "country": "Country",
    "federation": "Federation",
    "date": "Date",
    "meet_name": "MeetName",
    "meet_country": "MeetCountry",
    "class": "WeightClassKg",
    "bodyweight": "BodyweightKg",
    "age": "Age",
    "age_class": "AgeClass",
    "squat": "Best3SquatKg",
    "bench": "Best3BenchKg",
    "deadlift": "Best3DeadliftKg",
    "total": "TotalKg",
    "place": "Place",
}


def norm_date(value: str) -> str:
    value = (value or "").strip()
    if re.match(r"^\d{4}-\d{2}-\d{2}$", value):
        return value
    return ""


def norm_name(value: str) -> str:
    value = re.sub(r"\s+", " ", (value or "").replace("\xa0", " ")).strip()
    return value


def classification(meet_name: str, meet_country: str) -> str:
    if INTERNATIONAL_MEET_RE.search(meet_name or ""):
        return "international"
    if REGIONAL_MEET_RE.search(meet_name or "") and (meet_country or "").upper() in {"CHN", "CN", "CHINA"}:
        return "regional"
    return "other"


def nationality_known(country: str) -> bool:
    return bool((country or "").strip()) and (country or "").strip().upper() not in {"", "?", "UNKNOWN"}


def is_eligible(row: dict) -> tuple[bool, str]:
    """Return (eligible, reason). Keep reasons for the audit report."""
    date = row["date"]
    if not date or date < CUTOFF:
        return False, "before-2019-fibo"
    fed = row["federation"].upper().replace(" ", "-")
    if fed not in {x.replace(" ", "-") for x in WP_FEDERATIONS}:
        return False, "not-wp"
    kind = row["meet_kind"]
    country = row["country"].upper()
    if country in {"CHN", "CN", "CHINA"}:
        return True, "chinese-any-location"
    if not nationality_known(country):
        return True, "nationality-unknown-review"
    if kind == "regional" and row["meet_country"].upper() in {"CHN", "CN", "CHINA"}:
        return True, "foreign-regional-china"
    return False, "foreign-non-regional"


def read_rows(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        for raw in reader:
            date = norm_date(raw.get(CSV_COLUMNS["date"], ""))
            if not date:
                continue
            federation = (raw.get(CSV_COLUMNS["federation"], "") or "").strip()
            if federation.upper().replace(" ", "-") not in {x.replace(" ", "-") for x in WP_FEDERATIONS}:
                continue
            meet_name = norm_name(raw.get(CSV_COLUMNS["meet_name"], ""))
            meet_country = (raw.get(CSV_COLUMNS["meet_country"], "") or "").strip()
            row = {
                "name": norm_name(raw.get(CSV_COLUMNS["name"], "")),
                "sex": (raw.get(CSV_COLUMNS["sex"], "") or "").strip().upper()[:1],
                "country": (raw.get(CSV_COLUMNS["country"], "") or "").strip(),
                "federation": federation,
                "date": date,
                "meet_name": meet_name,
                "meet_country": meet_country,
                "class": (raw.get(CSV_COLUMNS["class"], "") or "").strip(),
                "bodyweight": raw.get(CSV_COLUMNS["bodyweight"], "") or "",
                "age": raw.get(CSV_COLUMNS["age"], "") or "",
                "age_class": (raw.get(CSV_COLUMNS["age_class"], "") or "").strip(),
                "squat": raw.get(CSV_COLUMNS["squat"], "") or "",
                "bench": raw.get(CSV_COLUMNS["bench"], "") or "",
                "deadlift": raw.get(CSV_COLUMNS["deadlift"], "") or "",
                "total": raw.get(CSV_COLUMNS["total"], "") or "",
                "place": raw.get(CSV_COLUMNS["place"], "") or "",
            }
            row["meet_kind"] = classification(meet_name, meet_country)
            row["eligible"], row["reason"] = is_eligible(row)
            if row["eligible"]:
                yield row


def as_float(value) -> float:
    try:
        return round(float(value), 1)
    except (TypeError, ValueError):
        return 0.0


def build(rows):
    best: dict[tuple, dict] = {}
    audit = {"rows": 0, "eligible": 0, "reasons": {}, "meets": {}}
    for row in rows:
        audit["rows"] += 1
        audit["eligible"] += 1
        audit["reasons"][row["reason"]] = audit["reasons"].get(row["reason"], 0) + 1
        audit["meets"][row["meet_kind"]] = audit["meets"].get(row["meet_kind"], 0) + 1
        if not row["name"] or row["sex"] not in {"M", "F"}:
            continue
        division = "junior" if (row["age"] or "").isdigit() and 18 <= int(row["age"]) < 23 else "open"
        class_key = (row["class"] or "").replace(" ", "").replace("KG", "").strip()
        if not class_key:
            continue
        for metric in METRICS:
            kg = as_float(row[metric])
            if kg <= 0:
                continue
            key = (division, row["sex"], class_key, metric)
            current = best.get(key)
            if current is None or kg > current["kg"]:
                best[key] = {
                    "kg": kg,
                    "athlete": row["name"],
                    "date": row["date"],
                    "country": row["country"] or "—",
                    "meet": row["meet_name"],
                    "meet_country": row["meet_country"],
                    "federation": row["federation"],
                    "eligibility": row["reason"],
                    "source": "OpenPowerlifting",
                }
    return best, audit


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="local OPL CSV (skip download)")
    parser.add_argument("--out", type=Path, default=Path(".tmp/opl/national-records.json"))
    parser.add_argument("--audit", type=Path, default=Path(".tmp/opl/national-audit.json"))
    parser.add_argument("--download", action="store_true", help="download the 160MB OPL CSV zip")
    args = parser.parse_args()

    if not args.input:
        if not args.download:
            parser.error("provide --input, or --download with network access")
        archive = args.out.with_suffix(".zip")
        archive.parent.mkdir(parents=True, exist_ok=True)
        print("downloading", OPL_URL, flush=True)
        urllib.request.urlretrieve(OPL_URL, archive)
        import zipfile

        with zipfile.ZipFile(archive) as zf:
            member = next((n for n in zf.namelist() if n.lower().endswith(".csv")), None)
            if not member:
                raise SystemExit("CSV not found in zip")
            zf.extract(member, archive.parent)
            args.input = archive.parent / member

    if not args.input or not args.input.exists():
        raise SystemExit(f"input not found: {args.input}")

    def rows_with_stats(path):
        for row in read_rows(path):
            yield row

    best, audit = build(rows_with_stats(args.input))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "schema": 1,
        "cutoff": CUTOFF,
        "source": "OpenPowerlifting",
        "source_url": OPL_URL,
        "input_sha256": sha256(args.input),
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "rules": [
            "2019-08-22 起",
            "中国国籍选手不限比赛地点",
            "外籍选手仅中国馆赛/地区赛",
        ],
        "records": [
            {
                "division": key[0],
                "sex": key[1],
                "class": key[2],
                "lift": key[3],
                **value,
            }
            for key, value in sorted(best.items())
        ],
    }
    args.out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    args.audit.write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
    print("wrote", args.out, "records", len(payload["records"]))
    print("audit", args.audit, "eligible", audit["eligible"], "reasons", audit["reasons"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
