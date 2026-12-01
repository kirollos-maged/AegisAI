# Phase 01 Handoff — Lab, Sysmon & Collector

- **Phase:** 01 (Days 1–4)
- **Owner:** Kiro (`kirollos-maged`)
- **Reviewer:** Karem (`yysef19`)
- **Target Tag (after PR merge):** `phase-01-complete`
- **Acceptance status:** Pending live Lab verification and reviewer sign-off.
- **Arabic status and reviewer guide:** [`docs/phase-01-status-and-review-ar.md`](../phase-01-status-and-review-ar.md)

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
- **Pull Request CI:** Added [`.github/workflows/tests.yml`](../../.github/workflows/tests.yml) to run pytest on Windows with Python 3.11 and 3.12 for pull requests and pushes to `main`.

## 2. Verification Status

- Local verification on the development machine: `5 passed`.
- The raw XML test now checks exact preservation of the supplied XML instead of depending on ElementTree's namespace-prefix formatting.
- GitHub Actions has not yet run for the new workflow; it needs to be pushed in a PR.
- Live Sysmon verification and `data/raw/sample_events.jsonl` have not been completed. Do not mark Phase 1 accepted or create its completion tag until Karem has verified them on the isolated Windows Lab VM.

---

## 3. How to Run & Verify

### Offline Verification (Reviewer / Lighter Machine)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m pytest -v
```

### Live Windows Lab VM Verification (Administrator PowerShell)

Use an isolated Windows VM with a clean snapshot and Host-only networking. Do not run Lab scenarios on a personal daily-use machine. Install Python 3.11+ and Git, clone the reviewed PR/branch, and download Sysmon only from Microsoft's Sysinternals site. If internet access is needed for setup, use NAT temporarily and switch back to Host-only before running the Lab scripts. Keep `Sysmon64.exe` available in the working directory or use its full path, then run:

```powershell
# 1. Install Sysmon with the repository config (after taking a clean VM snapshot)
Sysmon64.exe -accepteula -i lab\sysmon\sysmon-config.xml

# 2. Confirm Sysmon is running and a Notepad launch creates Event ID 1
powershell -ExecutionPolicy Bypass -File lab\scripts\verify_sysmon.ps1

# 3. Generate benign Lab events (12+ each of Event IDs 1, 3, and 11)
powershell -ExecutionPolicy Bypass -File lab\scripts\generate_sample_events.ps1

# 4. Run the Collector from an elevated terminal; use a fresh clone/output
python -m backend.app.collectors.sysmon_collector --output data/raw/sample_events.jsonl

# 5. Confirm at least 10 events of each required type and raw XML on every record
python lab\scripts\verify_sample_dataset.py --input data/raw/sample_events.jsonl

# 6. Re-run the collector; it should not append duplicate records
python -m backend.app.collectors.sysmon_collector --output data/raw/sample_events.jsonl
```

The verifier must exit with code `0`, report at least 30 events total, and show at least 10 each for IDs 1, 3, and 11. Inspect the JSONL to ensure every record has a non-empty `raw_event`. The second collector run should report zero newly collected events. Review the dataset for sensitive host/user/IP data before sharing or committing it. Take the `clean-lab-sysmon-ready` snapshot after Sysmon verification and before running any later scenarios.

---

## 4. Known Issues & Notes for Phase 2

1. **Administrator Privileges Required for Live Channel:** Reading `Microsoft-Windows-Sysmon/Operational` requires running the collector in an elevated terminal (or adding the user to *Event Log Readers*).
2. **Sample Dataset Generation:** `data/raw/sample_events.jsonl` must come from the live Sysmon Lab VM and pass the verifier before Phase 1 is accepted. Review it for sensitive host data before sharing.
3. **Phase 2 Contract Lock-In:** Karem should review the recommended nullable extensions in [`docs/event_schema.md`](../event_schema.md) (`sysmon_event_id`, `target_filename`, `destination_port`, `protocol`, `hashes`, `mitre_tactic`) and freeze the final contract in `docs/contracts.md`.

---

## 5. Reviewer Acceptance Checklist (Karem — `yysef19`)

- [ ] Cloned `https://github.com/kirollos-maged/AegisAI` and verified `main` branch protection requires a PR
- [ ] Ran `python -m pytest -v` and confirmed all collector unit tests pass
- [ ] Confirmed the pull request's Windows/Python 3.11 and 3.12 GitHub Actions jobs pass
- [ ] Confirmed Sysmon is running and `verify_sysmon.ps1` detects a fresh Notepad Event ID 1
- [ ] Generated `data/raw/sample_events.jsonl` on the isolated Lab VM and verified at least 10 events each for IDs 1, 3, and 11
- [ ] Verified `data/raw/sample_events.jsonl` passes `verify_sample_dataset.py` (>= 10 each of IDs 1, 3, 11; 100% have `raw_event`)
- [ ] Ran the Collector twice and confirmed the second run does not duplicate records
- [ ] Reviewed `docs/event_schema.md` for Phase 2 implementation readiness
- [ ] Approved the PR; after merge, created the `phase-01-complete` tag
