# serve.ps1 - runs the Interview Cake Trainer on http://localhost and opens it in an app window.
# The desktop shortcut made by install.ps1 runs this hidden. To run it by hand:
#   Set-ExecutionPolicy -Scope Process Bypass -Force; .\tools\serve.ps1
# It stops by itself 20 minutes after the trainer window is closed.

param(
    [int]$Port = 8765,
    [string]$Root = "",
    [switch]$NoBrowser,
    [int]$IdleMinutes = 20
)

$ErrorActionPreference = "Stop"
if (-not $Root) {
    $here = Split-Path -Parent $MyInvocation.MyCommand.Path
    $Root = if (Test-Path (Join-Path $here "app\index.html")) { Join-Path $here "app" } else { Join-Path (Split-Path -Parent $here) "app" }
}
$Root = (Resolve-Path $Root).Path
if (-not (Test-Path (Join-Path $Root "pyodide\pyodide.asm.wasm"))) {
    $getter = Join-Path (Split-Path -Parent $MyInvocation.MyCommand.Path) "get-runtime.ps1"
    if (Test-Path $getter) { & $getter } else { Write-Host "The Python runtime is missing. Run tools\get-runtime.ps1 from the trainer folder." -ForegroundColor Red; exit 1 }
}
$url = "http://localhost:$Port/"

function Open-Window([string]$u) {
    if ($NoBrowser) { return }
    $edge = @("${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe", "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
    $chrome = @("$env:ProgramFiles\Google\Chrome\Application\chrome.exe", "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe", "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
    if ($chrome) { Start-Process $chrome "--app=$u" }
    elseif ($edge) { Start-Process $edge "--app=$u" }
    else { Start-Process $u }
}

# Already running? Just open another window.
try {
    $r = Invoke-WebRequest -UseBasicParsing -Uri ($url + "__ping") -TimeoutSec 2
    if ($r.StatusCode -eq 204) { Open-Window $url; exit 0 }
} catch { }

$types = @{
    ".html" = "text/html; charset=utf-8"; ".js" = "text/javascript; charset=utf-8"; ".css" = "text/css; charset=utf-8"
    ".json" = "application/json; charset=utf-8"; ".wasm" = "application/wasm"; ".png" = "image/png"; ".svg" = "image/svg+xml"
    ".ico" = "image/x-icon"; ".py" = "text/plain; charset=utf-8"; ".zip" = "application/zip"
}

$listener = New-Object System.Net.HttpListener
$listener.Prefixes.Add($url)
try { $listener.Start() } catch { Write-Host "Port $Port is busy. Run with -Port 8766." -ForegroundColor Red; exit 1 }
Write-Host "Interview Cake Trainer: $url  (serving $Root)" -ForegroundColor Green
Open-Window $url

$last = Get-Date
$task = $listener.GetContextAsync()
try {
    while ($true) {
        if (-not $task.Wait(1000)) {
            if (((Get-Date) - $last).TotalMinutes -ge $IdleMinutes) { break }
            continue
        }
        $ctx = $task.Result
        $task = $listener.GetContextAsync()
        $last = Get-Date
        $res = $ctx.Response
        try {
            $path = [Uri]::UnescapeDataString($ctx.Request.Url.AbsolutePath).TrimStart("/")
            if ($path -eq "__ping") { $res.StatusCode = 204; $res.Close(); continue }
            if (-not $path) { $path = "index.html" }
            $file = [System.IO.Path]::GetFullPath((Join-Path $Root $path))
            if (-not $file.StartsWith($Root, [StringComparison]::OrdinalIgnoreCase) -or -not (Test-Path $file -PathType Leaf)) {
                $res.StatusCode = 404; $res.Close(); continue
            }
            $ext = [System.IO.Path]::GetExtension($file).ToLower()
            $res.ContentType = if ($types.ContainsKey($ext)) { $types[$ext] } else { "application/octet-stream" }
            $res.AddHeader("Cache-Control", "no-cache")
            $bytes = [System.IO.File]::ReadAllBytes($file)
            $res.ContentLength64 = $bytes.Length
            $res.OutputStream.Write($bytes, 0, $bytes.Length)
            $res.Close()
        } catch {
            try { $res.StatusCode = 500; $res.Close() } catch { }
        }
    }
} finally {
    $listener.Stop()
}
