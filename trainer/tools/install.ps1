# install.ps1 - installs the Interview Cake Trainer for this Windows user and adds a desktop shortcut.
# Run from the trainer folder (trainer\ in cs-skillbuilder):
#   Set-ExecutionPolicy -Scope Process Bypass -Force; .\tools\install.ps1
# Re-running it updates the installed copy and keeps your progress (progress lives in the browser).

param(
    [string]$InstallDir = (Join-Path $env:LOCALAPPDATA "InterviewCakeTrainer"),
    [int]$Port = 8765,
    [switch]$NoLaunch
)

$ErrorActionPreference = "Stop"
function Step([string]$m) { Write-Host "`n== $m" -ForegroundColor Cyan }
function Ok([string]$m) { Write-Host "   $m" -ForegroundColor Green }

$src = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
if (-not (Test-Path (Join-Path $src "app\index.html"))) { throw "Run this from the trainer folder (app\index.html not found next to tools\)." }

Step "1. Python runtime"
& (Join-Path $src "tools\get-runtime.ps1")

Step "2. Copy the trainer to $InstallDir"
New-Item -ItemType Directory -Force -Path $InstallDir | Out-Null
if (Test-Path (Join-Path $InstallDir "app")) { Remove-Item -Recurse -Force (Join-Path $InstallDir "app") }
Copy-Item -Recurse -Force (Join-Path $src "app") (Join-Path $InstallDir "app")
Copy-Item -Force (Join-Path $src "tools\serve.ps1") (Join-Path $InstallDir "serve.ps1")
Ok "Copied app and serve.ps1"

Step "3. Desktop and Start menu shortcuts"
$ps = Join-Path $env:SystemRoot "System32\WindowsPowerShell\v1.0\powershell.exe"
$launchArgs = "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$(Join-Path $InstallDir 'serve.ps1')`" -Port $Port"
$icon = @("$env:ProgramFiles\Google\Chrome\Application\chrome.exe", "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $icon) { $icon = "$env:SystemRoot\System32\shell32.dll" }
$shell = New-Object -ComObject WScript.Shell
$targets = @(
    (Join-Path ([Environment]::GetFolderPath("Desktop")) "Interview Cake Trainer.lnk"),
    (Join-Path ([Environment]::GetFolderPath("Programs")) "Interview Cake Trainer.lnk")
)
foreach ($t in $targets) {
    $lnk = $shell.CreateShortcut($t)
    $lnk.TargetPath = $ps
    $lnk.Arguments = $launchArgs
    $lnk.WorkingDirectory = $InstallDir
    $lnk.IconLocation = "$icon,0"
    $lnk.Description = "Interview Cake Trainer: lessons, visualizations and tests for 33 problems"
    $lnk.WindowStyle = 7
    $lnk.Save()
    Ok $t
}

Step "4. Done"
Ok "Double-click 'Interview Cake Trainer' on your desktop to start it."
Ok "It opens at http://localhost:$Port/ in an app window. Your code and progress are saved in that browser profile."
if (-not $NoLaunch) { Start-Process $ps $launchArgs -WindowStyle Hidden }
