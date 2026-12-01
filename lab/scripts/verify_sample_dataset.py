"""Verify that data/raw/sample_events.jsonl satisfies Phase 1 dataset requirements."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

REQUIRED_PER_TYPE = 10
REQUIRED_EVENT_IDS = (1, 3, 11)
REQUIRED_KEYS = ("record_id", "sysmon_event_id", "timestamp", "host", "raw_event")


def verify_dataset(path: Path) -> int:
    """Validate JSONL integrity, required fields, and minimum per-type counts."""
    if not path.exists():
        print(f"[FAIL] Dataset file not found: {path}", file=sys.stderr)
        return 1

    counts: Counter[int] = Counter()
    processes: Counter[str] = Counter()
    total = 0

    with path.open("r", encoding="utf-8") as handle:
        for line_no, raw_line in enumerate(handle, start=1):
            stripped = raw_line.strip()
            if not stripped:
                continue
            try:
                record = json.loads(stripped)
            except json.JSONDecodeError as exc:
                print(f"[FAIL] Invalid JSON on line {line_no}: {exc}", file=sys.stderr)
                return 1

            total += 1
            for key in REQUIRED_KEYS:
                value = record.get(key)
                if value is None or (isinstance(value, str) and not value.strip()):
                    print(f"[FAIL] Line {line_no} missing non-empty '{key}'.", file=sys.stderr)
                    return 1

            event_id = int(record["sysmon_event_id"])
            counts[event_id] += 1
            parsed = record.get("parsed_data") or {}
            image = parsed.get("Image")
            if image:
                processes[Path(image).name] += 1

    print(f"Total valid events: {total}")
    failed = False
    for eid in REQUIRED_EVENT_IDS:
        count = counts[eid]
        status = "PASS" if count >= REQUIRED_PER_TYPE else "FAIL"
        print(f"  Event ID {eid:>2}: {count:>4} [{status}] (minimum {REQUIRED_PER_TYPE})")
        if count < REQUIRED_PER_TYPE:
            failed = True

    if total < 30:
        print(f"[FAIL] Total events {total} < 30.", file=sys.stderr)
        failed = True

    if processes:
        top = ", ".join(f"{name} ({cnt})" for name, cnt in processes.most_common(6))
        print(f"Top processes: {top}")

    return 1 if failed else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify AegisAI Phase 1 sample_events.jsonl.")
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("data/raw/sample_events.jsonl"),
        help="Path to the JSONL sample dataset.",
    )
    args = parser.parse_args()
    return verify_dataset(args.input)


if __name__ == "__main__":
    raise SystemExit(main())
