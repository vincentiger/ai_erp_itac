[CmdletBinding()]
param(
    [string]$Root = 'C:\ai_erp_itac',
    [int]$IntervalSeconds = 30
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$NginxRoot = Join-Path $Root 'nginx'
$NginxExe = Join-Path $NginxRoot 'nginx.exe'
$NginxConf = Join-Path $NginxRoot 'conf\nginx.conf'
$BackendBat = Join-Path $Root 'backend\start_backend.bat'
$LogPath = Join-Path $Root 'logs\service-watchdog.log'

function Write-WatchdogLog([string]$Message) {
    New-Item -ItemType Directory -Path (Split-Path $LogPath) -Force | Out-Null
    Add-Content -LiteralPath $LogPath -Value ("{0:u} {1}" -f (Get-Date), $Message)
}

function Test-ListeningPort([int]$Port) {
    return $null -ne (Get-NetTCPConnection -State Listen -LocalPort $Port -ErrorAction SilentlyContinue | Select-Object -First 1)
}

function Start-NginxIfNeeded {
    $needsHttps = Select-String -LiteralPath $NginxConf -Pattern 'listen\s+443\s+ssl' -Quiet
    $healthy = (Test-ListeningPort 81) -and ((-not $needsHttps) -or (Test-ListeningPort 443))
    if ($healthy) { return }

    Write-WatchdogLog 'nginx is not healthy; restarting nginx.'
    Get-Process -Name nginx -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
    & $NginxExe -t -p $NginxRoot -c 'conf\nginx.conf' 2>&1 | ForEach-Object { Write-WatchdogLog ([string]$_) }
    if ($LASTEXITCODE -ne 0) {
        Write-WatchdogLog "nginx configuration test failed with exit code $LASTEXITCODE."
        return
    }
    Start-Process -FilePath $NginxExe -ArgumentList @('-p', $NginxRoot, '-c', 'conf\nginx.conf') -WindowStyle Hidden
    Write-WatchdogLog 'nginx start requested.'
}

function Test-BackendProcess {
    return $null -ne (Get-CimInstance Win32_Process -Filter "Name = 'cmd.exe'" -ErrorAction SilentlyContinue |
        Where-Object { $_.CommandLine -match 'backend[\\/]start_backend\.bat' } |
        Select-Object -First 1)
}

function Start-BackendIfNeeded {
    if (Test-ListeningPort 8080) { return }
    if (Test-BackendProcess) {
        Write-WatchdogLog 'backend watchdog exists; waiting for port 8080.'
        return
    }
    Write-WatchdogLog 'backend is not running; starting backend watchdog.'
    Start-Process -FilePath $env:ComSpec -ArgumentList @('/c', "`"$BackendBat`"") -WorkingDirectory $Root -WindowStyle Hidden
}

Write-WatchdogLog "service watchdog started. Root=$Root"
while ($true) {
    try {
        Start-NginxIfNeeded
        Start-BackendIfNeeded
    } catch {
        Write-WatchdogLog ("watchdog error: " + $_.Exception.Message)
    }
    Start-Sleep -Seconds ([Math]::Max(10, $IntervalSeconds))
}
