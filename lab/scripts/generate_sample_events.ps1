<#
.SYNOPSIS
    Generates 36+ benign Sysmon events (12+ each of Event ID 1, 3, and 11) in an isolated Lab.
#>
param(
    [int]$NetworkPort = 18888,
    [string]$TempDir = "C:\Temp\aegis_sample_lab"
)

$ErrorActionPreference = "Stop"

Write-Host "[1/3] Generating 12+ Event ID 1 (Process Creation) events..." -ForegroundColor Cyan
$proc = Start-Process -FilePath "notepad.exe" -PassThru
Start-Sleep -Milliseconds 800
if (-not $proc.HasExited) { Stop-Process -Id $proc.Id -Force -ErrorAction SilentlyContinue }

$commands = @(
    @("cmd.exe", "/c echo aegis_sample_1"),
    @("cmd.exe", "/c ver"),
    @("whoami.exe", ""),
    @("hostname.exe", ""),
    @("ipconfig.exe", ""),
    @("systeminfo.exe", ""),
    @("net.exe", "user"),
    @("arp.exe", "-a"),
    @("route.exe", "print"),
    @("tasklist.exe", "/fi `"imagename eq explorer.exe`""),
    @("powershell.exe", "-NoProfile -Command `"Get-Date | Out-Null`"")
)
foreach ($c in $commands) {
    if ($c[1]) {
        Start-Process -FilePath $c[0] -ArgumentList $c[1] -Wait -WindowStyle Hidden
    } else {
        Start-Process -FilePath $c[0] -Wait -WindowStyle Hidden
    }
}

Write-Host "[2/3] Generating 12 Event ID 3 (Network Connection) events via loopback HTTP server..." -ForegroundColor Cyan
$serverProc = Start-Process -FilePath "python" -ArgumentList "-m http.server $NetworkPort --bind 127.0.0.1" -PassThru -WindowStyle Hidden
Start-Sleep -Seconds 2
try {
    for ($i = 1; $i -le 12; $i++) {
        # Run short-lived PowerShell/curl requests so Sysmon NetworkConnect logs distinct connections cleanly
        Start-Process -FilePath "powershell.exe" -ArgumentList "-NoProfile -Command `"try { Invoke-WebRequest -Uri http://127.0.0.1:$NetworkPort/ -UseBasicParsing -TimeoutSec 2 | Out-Null } catch {}`"" -Wait -WindowStyle Hidden
        Start-Sleep -Milliseconds 150
    }
} finally {
    if ($serverProc -and -not $serverProc.HasExited) {
        Stop-Process -Id $serverProc.Id -Force -ErrorAction SilentlyContinue
    }
}

Write-Host "[3/3] Generating 12 Event ID 11 (File Create) events in $TempDir..." -ForegroundColor Cyan
New-Item -ItemType Directory -Path $TempDir -Force | Out-Null
try {
    for ($i = 1; $i -le 12; $i++) {
        $filePath = Join-Path $TempDir "sample_benign_$i.txt"
        Set-Content -Path $filePath -Value "AegisAI benign Phase 1 file creation sample #$i at $(Get-Date -Format o)" -Encoding UTF8
        Start-Sleep -Milliseconds 100
    }
} finally {
    Remove-Item -Path $TempDir -Recurse -Force -ErrorAction SilentlyContinue
}

Write-Host "Done! Now run the Python collector to export events to data/raw/sample_events.jsonl:" -ForegroundColor Green
Write-Host "  python -m backend.app.collectors.sysmon_collector --output data/raw/sample_events.jsonl"
