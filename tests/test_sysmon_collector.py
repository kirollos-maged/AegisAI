"""Unit tests for the Phase 1 Sysmon Collector and sample dataset verifier."""

from __future__ import annotations

import json
from pathlib import Path
import xml.etree.ElementTree as ET

from backend.app.collectors.sysmon_collector import SysmonCollector, parse_sysmon_xml
from lab.scripts.verify_sample_dataset import verify_dataset

FIXTURE_PATH = Path(__file__).parent / "fixtures" / "sysmon_samples.xml"


def _load_fixture_events() -> list[str]:
    root = ET.fromstring(FIXTURE_PATH.read_text(encoding="utf-8"))
    return [ET.tostring(child, encoding="unicode") for child in root]


def test_parse_sysmon_xml_supported_events_and_raw_preserved() -> None:
    xml_events = _load_fixture_events()
    parsed = [parse_sysmon_xml(x) for x in xml_events]

    # Events 1, 3, 11 are parsed; unsupported EventID 7 becomes None
    assert parsed[0] is not None
    assert parsed[0].sysmon_event_id == 1
    assert parsed[0].record_id == 101
    assert parsed[0].host == "LAB-WIN11-01"
    assert parsed[0].parsed_data["Image"].endswith("notepad.exe")
    assert parsed[0].raw_event == xml_events[0]

    assert parsed[1] is not None
    assert parsed[1].sysmon_event_id == 3
    assert parsed[1].parsed_data["DestinationPort"] == "18888"
    assert parsed[1].raw_event == xml_events[1]

    assert parsed[2] is not None
    assert parsed[2].sysmon_event_id == 11
    assert parsed[2].parsed_data["TargetFilename"].endswith("sample_benign_1.txt")
    assert parsed[2].raw_event == xml_events[2]

    assert parsed[3] is None
    assert parse_sysmon_xml("") is None


def test_collector_handles_empty_log_without_crashing(tmp_path: Path) -> None:
    output = tmp_path / "events.jsonl"
    state = tmp_path / ".collector_state.json"

    collector = SysmonCollector(
        output_path=output,
        state_path=state,
        newest_id_getter=lambda _ch: None,
        xml_fetcher=lambda _since, _ch: [],
    )
    count = collector.run_once()
    assert count == 0
    assert not output.exists()


def test_collector_deduplicates_using_record_id_bookmark(tmp_path: Path) -> None:
    xml_events = _load_fixture_events()[:3]  # RecordIds 101, 102, 103
    output = tmp_path / "events.jsonl"
    state = tmp_path / ".collector_state.json"

    def fake_fetch(since_id: int, _ch: str) -> list[str]:
        return [
            x
            for x in xml_events
            if (ev := parse_sysmon_xml(x)) is not None and ev.record_id > since_id
        ]

    collector = SysmonCollector(
        output_path=output,
        state_path=state,
        newest_id_getter=lambda _ch: 103,
        xml_fetcher=fake_fetch,
    )

    first_count = collector.run_once()
    second_count = collector.run_once()

    assert first_count == 3
    assert second_count == 0
    lines = output.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 3
    assert json.loads(state.read_text(encoding="utf-8"))["last_record_id"] == 103


def test_collector_resets_bookmark_after_snapshot_or_log_clear(tmp_path: Path) -> None:
    xml_events = _load_fixture_events()[:1]  # RecordId 101
    output = tmp_path / "events.jsonl"
    state = tmp_path / ".collector_state.json"
    state.write_text(json.dumps({"last_record_id": 500}), encoding="utf-8")

    collector = SysmonCollector(
        output_path=output,
        state_path=state,
        newest_id_getter=lambda _ch: 101,
        xml_fetcher=lambda since_id, _ch: xml_events if since_id == 0 else [],
    )

    count = collector.run_once()
    assert count == 1
    assert json.loads(state.read_text(encoding="utf-8"))["last_record_id"] == 101


def test_verify_sample_dataset_pass_and_fail(tmp_path: Path) -> None:
    valid_path = tmp_path / "sample_events.jsonl"
    rows = []
    rec_id = 1
    for eid in (1, 3, 11):
        for _ in range(10):
            rows.append(
                json.dumps(
                    {
                        "record_id": rec_id,
                        "sysmon_event_id": eid,
                        "timestamp": "2026-12-01T11:20:00Z",
                        "host": "LAB-WIN11-01",
                        "parsed_data": {"Image": "C:\\Windows\\System32\\cmd.exe"},
                        "raw_event": f"<Event><System><EventID>{eid}</EventID></System></Event>",
                    }
                )
            )
            rec_id += 1
    valid_path.write_text("\n".join(rows) + "\n", encoding="utf-8")
    assert verify_dataset(valid_path) == 0

    incomplete_path = tmp_path / "incomplete.jsonl"
    incomplete_path.write_text("\n".join(rows[:15]) + "\n", encoding="utf-8")
    assert verify_dataset(incomplete_path) == 1
