# Phase 01 Handoff — Lab, Sysmon & Collector

- **Phase:** 01 (Days 1–4)
- **Owner:** Kiro (`kirollos-maged`)
- **Reviewer:** Karem (`yysef19`)
- **Target Tag (after PR merge):** `phase-01-complete`

---

## 1. What Was Built

- **Repository Structure:** Initialized `AegisAI` with `backend/app/` (`collectors`, `normalization`, `detection`, `correlation`, `prediction`, `response`, `api`), `frontend/`, `data/raw/`, `data/processed/`, `lab/`, `tests/`, `docs/`, `.gitignore`, `.github/pull_request_template.md`, `requirements.txt`, and `README.md`.
- **Sysmon Configuration:** Added [`lab/sysmon/sysmon-config.xml`](../../lab/sysmon/sysmon-config.xml) (`schemaversion="4.90"`, SHA-256 hashing) covering Event IDs **1** (ProcessCreate), **3** (NetworkConnect), and **11** (FileCreate), excluding the collector output folder to avoid self-logging loops.
- **Python Sysmon Collector:** Implemented [`backend/app/collectors/sysmon_collector.py`](../../backend/app/collectors/sysmon_collector.py) and [`models.py`](../../backend/app/collectors/models.py):
  - Incremental XPath queries for Event IDs `1, 3, 11` via `pywin32` (`win32evtlog`)
  - Atomic `RecordId` bookmark persistence (`data/raw/.collector_state.json`) + automatic reset on snapshot revert or log clear
  - Safe empty-log handling (exits cleanly with code `0`)
  - Lossless `raw_event` XML preservation in JSON Lines (`.jsonl`)
- **Lab Verification & Sample Scripts:**
  - [`lab/scripts/verify_sysmon.ps1`](../../lab/scripts/verify_sysmon.ps1) (Notepad Event ID 1 check)
  - [`lab/scripts/generate_sample_events.ps1`](../../lab/scripts/generate_sample_events.ps1) (36+ benign events across IDs 1, 3, 11)
  - [`lab/scripts/verify_sample_dataset.py`](../../lab/scripts/verify_sample_dataset.py) (automated dataset verification)
- **Unit Tests:** Added [`tests/fixtures/sysmon_samples.xml`](../../tests/fixtures/sysmon_samples.xml) and [`tests/test_sysmon_collector.py`](../../tests/test_sysmon_collector.py).
- **Draft Event Schema:** Wrote [`docs/event_schema.md`](../event_schema.md) covering all core fields plus recommended Phase 2 contract extensions.

---

## 2. How to Run & Verify

### Offline Verification (Reviewer / Lighter Machine)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest -v
```

### Live Windows Lab VM Verification (Administrator PowerShell)
```powershell
# 1. Install Sysmon with repo config (after taking clean VM Snapshot)
Sysmon64.exe -accepteula -i lab\sysmon\sysmon-config.xml

# 2. Verify Event ID 1 on Notepad launch
powershell -ExecutionPolicy Bypass -File lab\scripts\verify_sysmon.ps1

# 3. Generate 30+ benign sample events (10+ each of IDs 1, 3, 11)
powershell -ExecutionPolicy Bypass -File lab\scripts\generate_sample_events.ps1

# 4. Run the Collector with one command
python -m backend.app.collectors.sysmon_collector --output data/raw/sample_events.jsonl

# 5. Verify dataset counts and raw_event presence
python lab\scripts\verify_sample_dataset.py --input data/raw/sample_events.jsonl
```

---

## 3. Known Issues & Notes for Phase 2

1. **Administrator Privileges Required for Live Channel:** Reading `Microsoft-Windows-Sysmon/Operational` requires running the collector in an elevated terminal (or adding the user to *Event Log Readers*).
2. **Sample Dataset Generation:** `data/raw/sample_events.jsonl` must be generated on the live Sysmon Lab VM by running steps 1–5 above and committed before closing the Phase 1 PR (make sure no sensitive host data is included).
3. **Phase 2 Contract Lock-In:** Karem should review the recommended nullable extensions in [`docs/event_schema.md`](../event_schema.md) (`sysmon_event_id`, `target_filename`, `destination_port`, `protocol`, `hashes`, `mitre_tactic`) and freeze the final contract in `docs/contracts.md`.

---

## 4. Reviewer Acceptance Checklist (Karem — `yysef19`)

- [ ] Cloned `https://github.com/kirollos-maged/AegisAI` and verified `main` branch protection requires a PR
- [ ] Ran `pytest -v` and confirmed all collector unit tests pass
- [ ] Verified `data/raw/sample_events.jsonl` passes `verify_sample_dataset.py` (>= 10 each of IDs 1, 3, 11; 100% have `raw_event`)
- [ ] Verified live `notepad.exe` Event ID 1 and one-command Collector execution on the Lab VM
- [ ] Reviewed `docs/event_schema.md` for Phase 2 implementation readiness
- [ ] Approved & merged PR to `main`, then tagged `phase-01-complete`
