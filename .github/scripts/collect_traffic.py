#!/usr/bin/env python3
import argparse
import csv
import datetime
import json
import os
import subprocess
import sys
from pathlib import Path

DAILY_FIELDS = ["date", "count", "uniques"]
PATHS_FIELDS = ["snapshot_date", "rank", "path", "title", "count", "uniques"]
REFERRERS_FIELDS = ["snapshot_date", "rank", "referrer", "count", "uniques"]

AUTH_HINT = (
    "토큰이 이 저장소의 Administration(read) 권한을 가진 "
    "fine-grained PAT인지 확인하세요."
)


def fetch(repo, endpoint):
    result = subprocess.run(
        ["gh", "api", f"repos/{repo}/traffic/{endpoint}"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        message = [f"Traffic API 호출 실패: {repo} traffic/{endpoint}"]
        message.append((result.stderr or result.stdout).strip())
        if any(code in result.stderr + result.stdout for code in ("401", "403", "404")):
            message.append(AUTH_HINT)
        sys.exit("\n".join(message))
    return json.loads(result.stdout)


def read_rows(path, fields):
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != fields:
            sys.exit(f"{path}: 헤더가 {fields}와 다릅니다: {reader.fieldnames}")
        return list(reader)


def write_rows(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def merge_daily(existing, items):
    by_date = {row["date"]: row for row in existing}
    for item in items:
        date = item["timestamp"][:10]
        by_date[date] = {
            "date": date,
            "count": item["count"],
            "uniques": item["uniques"],
        }
    return [by_date[date] for date in sorted(by_date)]


def merge_snapshot(existing, snapshot_date, new_rows):
    if not new_rows:
        return existing
    kept = [row for row in existing if row["snapshot_date"] != snapshot_date]
    merged = kept + new_rows
    return sorted(merged, key=lambda row: (row["snapshot_date"], int(row["rank"])))


def paths_rows(snapshot_date, items):
    return [
        {
            "snapshot_date": snapshot_date,
            "rank": rank,
            "path": item["path"],
            "title": item["title"],
            "count": item["count"],
            "uniques": item["uniques"],
        }
        for rank, item in enumerate(items, start=1)
    ]


def referrers_rows(snapshot_date, items):
    return [
        {
            "snapshot_date": snapshot_date,
            "rank": rank,
            "referrer": item["referrer"],
            "count": item["count"],
            "uniques": item["uniques"],
        }
        for rank, item in enumerate(items, start=1)
    ]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY"))
    parser.add_argument("--data-dir", required=True, type=Path)
    parser.add_argument(
        "--snapshot-date",
        default=datetime.datetime.now(datetime.timezone.utc).date().isoformat(),
    )
    args = parser.parse_args()
    if not args.repo:
        sys.exit("--repo 또는 GITHUB_REPOSITORY가 필요합니다.")

    views = fetch(args.repo, "views")
    clones = fetch(args.repo, "clones")
    paths = fetch(args.repo, "popular/paths")
    referrers = fetch(args.repo, "popular/referrers")

    args.data_dir.mkdir(parents=True, exist_ok=True)
    targets = {
        "views.csv": (
            DAILY_FIELDS,
            lambda rows: merge_daily(rows, views.get("views", [])),
        ),
        "clones.csv": (
            DAILY_FIELDS,
            lambda rows: merge_daily(rows, clones.get("clones", [])),
        ),
        "paths.csv": (
            PATHS_FIELDS,
            lambda rows: merge_snapshot(
                rows, args.snapshot_date, paths_rows(args.snapshot_date, paths)
            ),
        ),
        "referrers.csv": (
            REFERRERS_FIELDS,
            lambda rows: merge_snapshot(
                rows, args.snapshot_date, referrers_rows(args.snapshot_date, referrers)
            ),
        ),
    }
    for name, (fields, merge) in targets.items():
        path = args.data_dir / name
        merged = merge(read_rows(path, fields))
        write_rows(path, fields, merged)
        print(f"{name}: {len(merged)}행")


if __name__ == "__main__":
    main()
