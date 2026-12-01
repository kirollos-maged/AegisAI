# AegisAI Windows Lab Guide

All telemetry tests, attack simulations, and response executions run **exclusively inside an isolated Windows Lab VM**.

## 1. Snapshot Policy

1. Create a clean base snapshot (`clean-base-pre-sysmon`) after installing Windows, Python 3.11+, and Git.
2. Install Sysmon using the version-controlled configuration (as Administrator):
   ```powershell
   Sysmon64.exe -accepteula -i lab\sysmon\sysmon-config.xml
   ```
3. Run the Notepad verification script:
   ```powershell
   powershell -ExecutionPolicy Bypass -File lab\scripts\verify_sysmon.ps1
   ```
4. Confirm raw Sysmon logs appear:
   ```powershell
   Get-WinEvent -LogName "Microsoft-Windows-Sysmon/Operational" -MaxEvents 10
   ```
5. Take a second clean snapshot (`clean-lab-sysmon-ready`) before running any scenarios.

## 2. Network Isolation & Phase 3 Readiness

- Use **Host-Only** or an isolated internal virtual switch so test payloads never touch external networks.
- In Phase 3, allow outbound traffic from the Lab VM **only** to Karem's Backend host/port (`POST /events`) on the Host-Only/LAN subnet.

## 3. Updating Sysmon Configuration

Whenever `lab\sysmon\sysmon-config.xml` changes:
```powershell
Sysmon64.exe -c lab\sysmon\sysmon-config.xml
```
