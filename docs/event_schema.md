# AegisAI Unified Event Schema (Draft — Phase 1)

> **Status:** Draft created in Phase 1 by Kiro. To be reviewed and locked with Karem in Phase 2 (`docs/contracts.md`).

## 1. Core Phase 1 Fields

| Field | Type | Required | Nullable | Format / Rule |
| :--- | :--- | :---: | :---: | :--- |
| `event_id` | `string` | Yes | No | Deterministic ID: `sysmon-{host}-{record_id}` (prevents duplicates in Phase 2) |
| `timestamp` | `string` | Yes | No | UTC ISO-8601 (`YYYY-MM-DDTHH:MM:SS.ffffffZ`) |
| `host` | `string` | Yes | No | Windows computer hostname from Sysmon `System/Computer` |
| `source` | `string` | Yes | No | Fixed `"sysmon"` for Phase 1 collector |
| `event_type` | `string` | Yes | No | `"process_create"` (ID 1), `"network_connect"` (ID 3), `"file_create"` (ID 11) |
| `process_name` | `string` | Yes | Yes | Basename of `Image` (e.g. `powershell.exe`) |
| `process_id` | `integer` | Yes | Yes | OS Process ID (`ProcessId`) |
| `parent_process` | `string` | No | Yes | Basename/path of `ParentImage` (populated for Event ID 1; `null` for 3/11) |
| `command_line` | `string` | No | Yes | `CommandLine` (populated for Event ID 1; `null` for 3/11) |
| `user` | `string` | No | Yes | Windows account (`DOMAIN\user`) |
| `source_ip` | `string` | No | Yes | `SourceIp` (Event ID 3; `null` for 1/11) |
| `destination_ip` | `string` | No | Yes | `DestinationIp` (Event ID 3; `null` for 1/11) |
| `mitre_technique` | `string` | No | Yes | Default `null` at ingestion; populated by Phase 4/5 Detection Engine |
| `raw_event` | `string` | Yes | No | Full lossless raw Windows Event XML string |

## 2. Recommended Phase 2 Contract Extensions (For `docs/contracts.md`)

To support Correlation (Phase 4), ATT&CK Rules (Phase 5), Timeline (Phase 6), and Safe Response Verification (Phase 9) without schema migrations:

| Field | Type | Populated By | Purpose |
| :--- | :--- | :--- | :--- |
| `sysmon_event_id` | `integer` | `1 \| 3 \| 11` | Fast rule filtering |
| `record_id` | `integer` | Sysmon `EventRecordID` | Audit & collector traceability |
| `process_path` | `string \| null` | Sysmon `Image` | Full executable path for rules |
| `parent_process_id` | `integer \| null` | Sysmon `ParentProcessId` | Parent-child correlation |
| `target_filename` | `string \| null` | Event ID 11 `TargetFilename` | Suspicious path detection & quarantine |
| `source_port` | `integer \| null` | Event ID 3 `SourcePort` | Network correlation |
| `destination_port` | `integer \| null` | Event ID 3 `DestinationPort` | C2/beacon rules & firewall block |
| `protocol` | `string \| null` | Event ID 3 `Protocol` | `tcp` / `udp` |
| `hashes` | `string \| null` | Event ID 1 `Hashes` | SHA-256 hash matching |
| `mitre_tactic` | `string \| null` | Detection / ATT&CK mapping | Phase 6 timeline & scoring |

## 3. Sysmon-to-Schema Field Mapping

| Schema Field | Event ID 1 (`ProcessCreate`) | Event ID 3 (`NetworkConnect`) | Event ID 11 (`FileCreate`) |
| :--- | :--- | :--- | :--- |
| `event_type` | `"process_create"` | `"network_connect"` | `"file_create"` |
| `process_name` | `basename(Image)` | `basename(Image)` | `basename(Image)` |
| `process_id` | `int(ProcessId)` | `int(ProcessId)` | `int(ProcessId)` |
| `parent_process` | `basename(ParentImage)` | `null` | `null` |
| `command_line` | `CommandLine` | `null` | `null` |
| `user` | `User` | `User` | `User` |
| `source_ip` | `null` | `SourceIp` | `null` |
| `destination_ip` | `null` | `DestinationIp` | `null` |
| `target_filename` | `null` | `null` | `TargetFilename` |

## 4. Normalized JSON Examples

### Event ID 1 — Process Creation
```json
{
  "event_id": "sysmon-LAB-WIN11-01-101",
  "timestamp": "2026-12-01T11:20:05.123456Z",
  "host": "LAB-WIN11-01",
  "source": "sysmon",
  "event_type": "process_create",
  "sysmon_event_id": 1,
  "record_id": 101,
  "process_name": "notepad.exe",
  "process_path": "C:\\Windows\\System32\\notepad.exe",
  "process_id": 4820,
  "parent_process": "explorer.exe",
  "parent_process_id": 3312,
  "command_line": "\"C:\\Windows\\System32\\notepad.exe\"",
  "user": "LAB-WIN11-01\\lab_user",
  "source_ip": null,
  "destination_ip": null,
  "target_filename": null,
  "mitre_technique": null,
  "mitre_tactic": null,
  "raw_event": "<Event xmlns=\"http://schemas.microsoft.com/win/2004/08/events/event\">...</Event>"
}
```

### Event ID 3 — Network Connection
```json
{
  "event_id": "sysmon-LAB-WIN11-01-102",
  "timestamp": "2026-12-01T11:20:09.456789Z",
  "host": "LAB-WIN11-01",
  "source": "sysmon",
  "event_type": "network_connect",
  "sysmon_event_id": 3,
  "record_id": 102,
  "process_name": "powershell.exe",
  "process_path": "C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe",
  "process_id": 5100,
  "parent_process": null,
  "parent_process_id": null,
  "command_line": null,
  "user": "LAB-WIN11-01\\lab_user",
  "source_ip": "127.0.0.1",
  "source_port": 51422,
  "destination_ip": "127.0.0.1",
  "destination_port": 18888,
  "protocol": "tcp",
  "target_filename": null,
  "mitre_technique": null,
  "mitre_tactic": null,
  "raw_event": "<Event xmlns=\"http://schemas.microsoft.com/win/2004/08/events/event\">...</Event>"
}
```

### Event ID 11 — File Create
```json
{
  "event_id": "sysmon-LAB-WIN11-01-103",
  "timestamp": "2026-12-01T11:20:12.789012Z",
  "host": "LAB-WIN11-01",
  "source": "sysmon",
  "event_type": "file_create",
  "sysmon_event_id": 11,
  "record_id": 103,
  "process_name": "powershell.exe",
  "process_path": "C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe",
  "process_id": 5100,
  "parent_process": null,
  "parent_process_id": null,
  "command_line": null,
  "user": "LAB-WIN11-01\\lab_user",
  "source_ip": null,
  "destination_ip": null,
  "target_filename": "C:\\Temp\\aegis_sample_lab\\sample_benign_1.txt",
  "mitre_technique": null,
  "mitre_tactic": null,
  "raw_event": "<Event xmlns=\"http://schemas.microsoft.com/win/2004/08/events/event\">...</Event>"
}
```
