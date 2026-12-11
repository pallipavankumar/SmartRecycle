param([string]$DeviceSerial = '')
$ErrorActionPreference = 'Stop'
$projectRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
Set-Location -LiteralPath $projectRoot
$adbPath = Join-Path $env:LOCALAPPDATA 'Android\Sdk\platform-tools\adb.exe'
if ($env:ANDROID_HOME) { $adbPath = Join-Path $env:ANDROID_HOME 'platform-tools\adb.exe' }
if (-not (Test-Path -LiteralPath $adbPath)) { throw 'ADB not found. Install Android Studio SDK platform-tools or set ANDROID_HOME.' }
$phonePort = 18000
function Invoke-UsbAdb {
    param([string[]]$Arguments)
    # PowerShell 5.1 otherwise turns native stderr into a terminating error,
    # hiding ADB's actual diagnostic before we can inspect its exit code.
    $previousPreference = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        $outputLines = @(& $adbPath @Arguments 2>&1 | ForEach-Object { "$_" })
        $exitCode = $LASTEXITCODE
    } finally { $ErrorActionPreference = $previousPreference }
    return [pscustomobject]@{ ExitCode = $exitCode; Output = ($outputLines -join "`n") }
}
$runtimeDir = Join-Path $projectRoot 'backend\data'
New-Item -ItemType Directory -Path $runtimeDir -Force | Out-Null
$health = $null
try { $health = Invoke-RestMethod -Uri 'http://127.0.0.1:8000/api/health' -TimeoutSec 5 } catch {}
if ($health -and $health.apiVersion -ne 6) {
    $pidFile = Join-Path $runtimeDir 'server.pid'
    $ownedServer = $null
    if (Test-Path -LiteralPath $pidFile) {
        $recordedPid = [int](Get-Content -LiteralPath $pidFile)
        $ownedServer = Get-CimInstance Win32_Process -Filter "ProcessId = $recordedPid"
    }
    if ($ownedServer -and $ownedServer.CommandLine -match 'uvicorn.*backend\.server:app') {
        Stop-Process -Id $recordedPid
        Start-Sleep -Seconds 1
        $health = $null
    } else { throw 'An older backend is using port 8000. Stop that backend terminal, then run npm run android:usb again.' }
}
if (-not $health) {
    $pythonPath = Join-Path $projectRoot '.venv\Scripts\python.exe'
    if (-not (Test-Path -LiteralPath $pythonPath)) { $pythonPath = (Get-Command python -ErrorAction Stop).Source }
    $serverProcess = Start-Process -FilePath $pythonPath -ArgumentList '-m','uvicorn','backend.server:app','--host','127.0.0.1','--port','8000' -WorkingDirectory $projectRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $runtimeDir 'server.stdout.log') -RedirectStandardError (Join-Path $runtimeDir 'server.stderr.log')
    $serverProcess.Id | Set-Content -LiteralPath (Join-Path $runtimeDir 'server.pid')
    for ($attempt = 0; $attempt -lt 15; $attempt++) {
        Start-Sleep -Seconds 1
        try { $health = Invoke-RestMethod -Uri 'http://127.0.0.1:8000/api/health' -TimeoutSec 5; break } catch {}
    }
}
if (-not $health -or $health.apiVersion -ne 6 -or -not $health.generationReady) { throw 'Backend is not ready. Check backend/data/server.stderr.log, AI provider keys in backend/.env, and the local Blender installation.' }
Write-Host 'PC backend ready on port 8000.'
$deviceResult = Invoke-UsbAdb -Arguments @('devices')
if ($deviceResult.ExitCode -ne 0) { throw "ADB could not list devices: $($deviceResult.Output)" }
$deviceLines = $deviceResult.Output -split "`r?`n"
$readyDevices = @($deviceLines | Where-Object { $_ -match '^\S+\s+device$' } | ForEach-Object { ($_ -split '\s+')[0] })
if (-not $DeviceSerial) {
    if ($readyDevices.Count -gt 1) { throw 'Multiple devices connected. Run this script with -DeviceSerial <serial>.' }
    if ($readyDevices.Count -eq 0) {
        if ($deviceLines -match 'unauthorized') { throw 'Phone is connected but unauthorized. Unlock it and tap Allow USB debugging, then run npm run android:usb again.' }
        throw 'No ready phone detected. Reconnect the cable, enable USB debugging, and run npm run android:usb again.'
    }
    $DeviceSerial = $readyDevices[0]
}
if ($DeviceSerial -notin $readyDevices) {
    throw "Device $DeviceSerial is not ready. Unlock it, allow USB debugging, and check adb devices."
}
$reverseArgs = @('-s', $DeviceSerial, 'reverse', "tcp:$phonePort", 'tcp:8000')
$forward = Invoke-UsbAdb -Arguments $reverseArgs
if ($forward.ExitCode -ne 0 -and $forward.Output -match 'Address already in use|cannot bind listener') {
    # Remove only this project's listener. Never remove every mapping or stop
    # unrelated Android apps that might own a port.
    $null = Invoke-UsbAdb -Arguments @('-s', $DeviceSerial, 'reverse', '--remove', "tcp:$phonePort")
    $forward = Invoke-UsbAdb -Arguments $reverseArgs
}
if ($forward.ExitCode -ne 0) {
    if ($forward.Output -match 'Address already in use|cannot bind listener') {
        throw "Phone port $phonePort is already in use and ADB could not reclaim it. Close the phone service using that port or restart the phone, then run npm run android:usb again. ADB: $($forward.Output)"
    }
    throw "USB forwarding failed for $DeviceSerial (phone $phonePort -> PC 8000). Unlock the phone, allow USB debugging and retry. ADB: $($forward.Output)"
}
$reverseList = Invoke-UsbAdb -Arguments @('-s', $DeviceSerial, 'reverse', '--list')
if ($reverseList.ExitCode -ne 0 -or $reverseList.Output -notmatch "tcp:$phonePort\s+tcp:8000(?:\s|$)") {
    throw "ADB did not confirm phone $phonePort -> PC 8000. Run npm run android:usb again. ADB: $($reverseList.Output)"
}
Write-Host "Phone http://127.0.0.1:$phonePort -> PC http://127.0.0.1:8000."
Write-Host 'USB backend connection configured. Android Studio: select this phone and Run the app.'
Write-Host 'After pulling app changes, run npm run android:sync and Run the updated app in Android Studio once.'
Write-Host 'Android automatically uses USB. Open Settings > Scan connection > Check USB connection if needed, then Scan & learn.'
