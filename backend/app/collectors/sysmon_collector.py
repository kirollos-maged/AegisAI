"""Windows Sysmon Event Log collector (Event IDs 1, 3, and 11).

Reads events incrementally from ``Microsoft-Windows-Sysmon/Operational`` using
``RecordId`` bookmarking, preserves the full raw XML event in ``raw_event``, and
appends JSON Lines to ``data/raw/``.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
import logging
import os
from pathlib import Path
import sys
import time
from typing import Callable
import xml.etree.ElementTree as ET

from backend.app.collectors.models import (
    EVENT_XML_NAMESPACE,
    SUPPORTED_SYSMON_EVENT_IDS,
    SYSMON_CHANNEL,
    RawSysmonEvent,
)

logger = logging.getLogger("aegisai.collector")


class CollectorAccessError(RuntimeError):
    """Raised when the Sysmon channel cannot be opened due to permissions or setup."""


def parse_sysmon_xml(xml_str: str) -> RawSysmonEvent | None:
    """Parse raw Windows Event XML into a ``RawSysmonEvent``.

    Returns ``None`` if the XML belongs to an unsupported Sysmon Event ID or
    lacks mandatory System fields.
    """
    if not xml_str or not xml_str.strip():
        return None

    root = ET.fromstring(xml_str)
    system = root.find("ns:System", EVENT_XML_NAMESPACE)
    if system is None:
        return None

    event_id_elem = system.find("ns:EventID", EVENT_XML_NAMESPACE)
    record_id_elem = system.find("ns:EventRecordID", EVENT_XML_NAMESPACE)
    time_elem = system.find("ns:TimeCreated", EVENT_XML_NAMESPACE)
    computer_elem = system.find("ns:Computer", EVENT_XML_NAMESPACE)

    if event_id_elem is None or record_id_elem is None:
        return None

    sysmon_event_id = int(event_id_elem.text or 0)
    if sysmon_event_id not in SUPPORTED_SYSMON_EVENT_IDS:
        return None

    record_id = int(record_id_elem.text or 0)
    timestamp = (
        time_elem.attrib.get("SystemTime", "") if time_elem is not None else ""
    )
    host = (computer_elem.text or "").strip() if computer_elem is not None else ""

    parsed_data: dict[str, str] = {}
    event_data = root.find("ns:EventData", EVENT_XML_NAMESPACE)
    if event_data is not None:
        for data_node in event_data.findall("ns:Data", EVENT_XML_NAMESPACE):
            key = data_node.attrib.get("Name")
            if key:
                parsed_data[key] = data_node.text or ""

    # Prefer Sysmon UtcTime when available, normalized later in Phase 2.
    if not timestamp and "UtcTime" in parsed_data:
        timestamp = parsed_data["UtcTime"]

    return RawSysmonEvent(
        record_id=record_id,
        sysmon_event_id=sysmon_event_id,
        timestamp=timestamp,
        host=host,
        source="sysmon",
        parsed_data=parsed_data,
        raw_event=xml_str,
    )


def _import_win32evtlog():
    """Import pywin32's win32evtlog lazily so tests can run on any platform."""
    try:
        import win32evtlog  # type: ignore[import-not-found]
    except ImportError as exc:
        raise CollectorAccessError(
            "pywin32 is required on Windows to read Sysmon logs. "
            "Install dependencies with: pip install -r requirements.txt"
        ) from exc
    return win32evtlog


def get_newest_record_id(channel: str = SYSMON_CHANNEL) -> int | None:
    """Return the latest EventRecordID in ``channel``, or ``None`` if empty."""
    win32evtlog = _import_win32evtlog()
    try:
        handle = win32evtlog.EvtQuery(
            channel,
            win32evtlog.EvtQueryChannelPath | win32evtlog.EvtQueryReverseDirection,
            "*",
            None,
        )
    except Exception as exc:
        raise CollectorAccessError(
            f"Unable to open '{channel}'. Ensure Sysmon is installed and run as "
            f"Administrator (or Event Log Readers). Details: {exc}"
        ) from exc

    try:
        batch = win32evtlog.EvtNext(handle, 1)
    except Exception:
        return None
    if not batch:
        return None

    xml_str = win32evtlog.EvtRender(batch[0], win32evtlog.EvtRenderEventXml)
    root = ET.fromstring(xml_str)
    rec = root.find("ns:System/ns:EventRecordID", EVENT_XML_NAMESPACE)
    return int(rec.text) if rec is not None and rec.text else None


def query_sysmon_xml(
    since_record_id: int = 0,
    channel: str = SYSMON_CHANNEL,
    batch_size: int = 64,
) -> list[str]:
    """Fetch raw XML strings for Sysmon Event IDs 1, 3, 11 after ``since_record_id``."""
    win32evtlog = _import_win32evtlog()
    id_filter = " or ".join(f"EventID={eid}" for eid in sorted(SUPPORTED_SYSMON_EVENT_IDS))
    xpath = f"*[System[({id_filter}) and EventRecordID > {int(since_record_id)}]]"

    try:
        handle = win32evtlog.EvtQuery(
            channel,
            win32evtlog.EvtQueryChannelPath | win32evtlog.EvtQueryForwardDirection,
            xpath,
            None,
        )
    except Exception as exc:
        raise CollectorAccessError(
            f"Failed to query '{channel}'. Ensure Sysmon is running and you have "
            f"Administrator permissions. Details: {exc}"
        ) from exc

    results: list[str] = []
    while True:
        try:
            events = win32evtlog.EvtNext(handle, batch_size)
        except Exception:
            break
        if not events:
            break
        for ev_handle in events:
            results.append(
                win32evtlog.EvtRender(ev_handle, win32evtlog.EvtRenderEventXml)
            )
    return results


@dataclass
class SysmonCollector:
    """Stateful Sysmon collector with atomic RecordId bookmarking."""

    output_path: Path = Path("data/raw/events.jsonl")
    state_path: Path = Path("data/raw/.collector_state.json")
    channel: str = SYSMON_CHANNEL
    xml_fetcher: Callable[[int, str], list[str]] = query_sysmon_xml
    newest_id_getter: Callable[[str], int | None] = get_newest_record_id

    def load_last_record_id(self) -> int:
        """Load the last persisted RecordId, defaulting to 0 when absent."""
        if not self.state_path.exists():
            return 0
        try:
            payload = json.loads(self.state_path.read_text(encoding="utf-8"))
            return max(0, int(payload.get("last_record_id", 0)))
        except (OSError, ValueError, json.JSONDecodeError):
            logger.warning("Corrupted collector state at %s; starting from 0.", self.state_path)
            return 0

    def save_last_record_id(self, record_id: int) -> None:
        """Persist ``record_id`` atomically after events are safely written."""
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = self.state_path.with_suffix(".json.tmp")
        payload = {
            "channel": self.channel,
            "last_record_id": int(record_id),
        }
        tmp_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        os.replace(tmp_path, self.state_path)

    def collect_events(self) -> tuple[list[RawSysmonEvent], int]:
        """Collect new supported events and return ``(events, next_record_id)``."""
        last_id = self.load_last_record_id()
        newest_id = self.newest_id_getter(self.channel)

        if newest_id is None:
            # Event log is empty; never crash.
            return [], last_id

        if newest_id < last_id:
            logger.warning(
                "Detected Sysmon log reset/snapshot revert (newest=%d < saved=%d). "
                "Resetting bookmark to 0.",
                newest_id,
                last_id,
            )
            last_id = 0

        raw_xml_list = self.xml_fetcher(last_id, self.channel)
        parsed_events: list[RawSysmonEvent] = []
        max_seen_id = last_id

        for xml_str in raw_xml_list:
            ev = parse_sysmon_xml(xml_str)
            if ev is not None:
                parsed_events.append(ev)
                if ev.record_id > max_seen_id:
                    max_seen_id = ev.record_id

        return parsed_events, max(max_seen_id, newest_id if not parsed_events else max_seen_id)

    def run_once(self) -> int:
        """Collect new events, append to JSONL, update bookmark, and return count."""
        events, next_id = self.collect_events()
        if not events:
            if next_id != self.load_last_record_id():
                self.save_last_record_id(next_id)
            logger.info("No new Sysmon events (bookmark RecordId=%d).", next_id)
            return 0

        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        with self.output_path.open("a", encoding="utf-8") as handle:
            for ev in events:
                handle.write(json.dumps(ev.to_dict(), ensure_ascii=False) + "\n")
            handle.flush()

        self.save_last_record_id(next_id)
        logger.info(
            "Collected %d Sysmon events -> %s (bookmark RecordId=%d).",
            len(events),
            self.output_path,
            next_id,
        )
        return len(events)


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="AegisAI Phase 1 Windows Sysmon Collector (Event IDs 1, 3, 11)."
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/raw/events.jsonl"),
        help="Destination JSON Lines file (default: data/raw/events.jsonl).",
    )
    parser.add_argument(
        "--state-file",
        type=Path,
        default=Path("data/raw/.collector_state.json"),
        help="Path to RecordId checkpoint JSON file.",
    )
    parser.add_argument(
        "--watch",
        action="store_true",
        help="Continuously poll for new Sysmon events until interrupted.",
    )
    parser.add_argument(
        "--interval",
        type=float,
        default=2.0,
        help="Polling interval in seconds when --watch is enabled (default: 2.0).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    args = build_arg_parser().parse_args(argv)
    collector = SysmonCollector(output_path=args.output, state_path=args.state_file)

    try:
        if not args.watch:
            collector.run_once()
            return 0

        logger.info("Watching '%s' every %.1fs (Ctrl+C to stop)...", collector.channel, args.interval)
        while True:
            collector.run_once()
            time.sleep(args.interval)
    except KeyboardInterrupt:
        logger.info("Collector stopped by user.")
        return 0
    except CollectorAccessError as exc:
        logger.error("%s", exc)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
