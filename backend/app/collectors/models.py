"""Data structures for raw Sysmon events and collector checkpoints."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

SUPPORTED_SYSMON_EVENT_IDS: frozenset[int] = frozenset({1, 3, 11})
SYSMON_CHANNEL = "Microsoft-Windows-Sysmon/Operational"
EVENT_XML_NAMESPACE = {"ns": "http://schemas.microsoft.com/win/2004/08/events/event"}


@dataclass(slots=True)
class RawSysmonEvent:
    """Lossless representation of a single collected Sysmon event."""

    record_id: int
    sysmon_event_id: int
    timestamp: str
    host: str
    source: str
    parsed_data: dict[str, str]
    raw_event: str

    def to_dict(self) -> dict[str, Any]:
        """Serialize the event for JSON Lines storage or downstream transport."""
        return asdict(self)
