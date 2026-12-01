<#
.SYNOPSIS
    Verifies Sysmon installation and confirms Notepad execution logs Event ID 1.
#>
$ErrorActionPreference = "Stop"

Write-Host "[1/3] Checking Sysmon service status..." -ForegroundColor Cyan
$svc = Get-Service -Name "Sysmon64", "Sysmon" -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $svc) {
    Write-Error "Sysmon service not found. Install Sysmon first: Sysmon64.exe -accepteula -i lab\sysmon\sysmon-config.xml"
    exit 1
}
if ($svc.Status -ne "Running") {
    Write-Error "Sysmon service '$($svc.Name)' is in state '$($svc.Status)' instead of Running."
    exit 1
}
Write-Host "  OK: Service '$($svc.Name)' is Running." -ForegroundColor Green

Write-Host "[2/3] Launching notepad.exe to trigger Event ID 1..." -ForegroundColor Cyan
$before = Get-Date
$proc = Start-Process -FilePath "notepad.exe" -PassThru
Start-Sleep -Seconds 2
if (-not $proc.HasExited) {
    Stop-Process -Id $proc.Id -Force -ErrorAction SilentlyContinue
}

Write-Host "[3/3] Checking Microsoft-Windows-Sysmon/Operational for Event ID 1 (notepad.exe)..." -ForegroundColor Cyan
Start-Sleep -Seconds 1
$events = Get-WinEvent -LogName "Microsoft-Windows-Sysmon/Operational" -MaxEvents 25 |
    Where-Object { $_.Id -eq 1 -and $_.TimeCreated -ge $before.AddSeconds(-5) -and $_.Message -match "notepad\.exe" }

if ($events) {
    $first = $events | Select-Object -First 1
    Write-Host "  PASS: Detected Sysmon Event ID 1 for notepad.exe (RecordId=$($first.RecordId), Time=$($first.TimeCreated))." -ForegroundColor Green
    exit 0
} else {
    Write-Error "FAIL: No Sysmon Event ID 1 found for notepad.exe in recent events."
    exit 1
}
