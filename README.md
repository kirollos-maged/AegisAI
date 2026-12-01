# AegisAI

Lab-validated SOC pipeline for Windows Sysmon telemetry collection, event normalization, MITRE ATT&CK correlation, sequence prediction (Markov & LSTM), and human-approved safe response execution.

## Repository Structure

```text
AegisAI/
├── backend/app/
│   ├── collectors/      # Windows Sysmon event collector (Event IDs 1, 3, 11)
│   ├── normalization/   # Unified event schema normalization
│   ├── detection/       # Rule evaluation engine & detection rules
│   ├── correlation/     # Alert grouping & incident scoring
│   ├── prediction/      # Markov baseline, LSTM & risk scoring
│   ├── response/        # Whitelisted safe response handlers & verification
│   └── api/             # FastAPI REST endpoints
├── frontend/            # React SOC dashboard
├── data/
│   ├── raw/             # Raw collector JSONL dumps & sample_events.jsonl
│   └── processed/       # Exported training/evaluation datasets
├── lab/                 # Sysmon config & isolated Windows Lab scripts
├── tests/               # Unit and integration tests (pytest)
└── docs/                # Schemas, API contracts, and phase handoff docs
```

## Prerequisites

- **OS (Lab / Collector):** Windows 10/11 VM (Administrator privileges) + Microsoft Sysinternals Sysmon
- **Python:** 3.11+
- **Version Control:** Git (PR-only merges into `main`)

## Quick Start (Development & Testing)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest -v
```

## Running the Sysmon Collector (One Command)

Run inside an elevated PowerShell / terminal on the Windows Lab VM:

```powershell
python -m backend.app.collectors.sysmon_collector --output data/raw/events.jsonl
```

To continuously watch for new Sysmon events:

```powershell
python -m backend.app.collectors.sysmon_collector --output data/raw/events.jsonl --watch --interval 2
```

For Sysmon setup, sample event generation, and snapshot guidelines, see [lab/README.md](lab/README.md).

## Team Workflow Rules

1. Direct pushes to `main` are blocked; all changes land via Pull Request.
2. Pull requests and pushes to `main` run the Windows pytest workflow on Python 3.11 and 3.12.
3. Every phase requires Owner implementation, Reviewer verification, a merged PR, a Git tag, and a `docs/handoff/phase-XX.md` report.
4. All attack simulations and response executions are strictly confined to an isolated Lab VM with a clean Snapshot.
