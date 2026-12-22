# get-runtime.ps1 - downloads the Python runtime (Pyodide 0.26.2, the same build CS Skillbuilder uses)
# into app\pyodide. It isn't kept in git because it's about 14 MB of generated files.
# install.ps1 and serve.ps1 run this for you when the runtime is missing. To run it by hand:
#   Set-ExecutionPolicy -Scope Process Bypass -Force; .\tools\get-runtime.ps1

param([switch]$Force)

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$version = "0.26.2"
$wasmSha = "8F631D8453672664131B2D4C9C41F3ADF5D32E9EFDA2CB421D3FDF38CAB57A21"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$root = Split-Path -Parent $here
$dest = Join-Path $root "app\pyodide"
$need = @("pyodide.js", "pyodide.asm.js", "pyodide.asm.wasm", "pyodide-lock.json", "stdlib.js")

if (-not $Force -and -not ($need | Where-Object { -not (Test-Path (Join-Path $dest $_)) })) {
    Write-Host "   Python runtime already in $dest" -ForegroundColor Green
    exit 0
}

$tmp = Join-Path $env:TEMP ("pyodide-" + [Guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Force -Path $tmp | Out-Null
try {
    $tgz = Join-Path $tmp "pyodide.tgz"
    Write-Host "   Downloading Pyodide $version from the npm registry..."
    Invoke-WebRequest -UseBasicParsing -Uri "https://registry.npmjs.org/pyodide/-/pyodide-$version.tgz" -OutFile $tgz
    & tar.exe -xzf $tgz -C $tmp
    if ($LASTEXITCODE -ne 0) { throw "Could not unpack the Pyodide download (tar.exe failed)." }
    $pkg = Join-Path $tmp "package"
    $got = (Get-FileHash -Algorithm SHA256 (Join-Path $pkg "pyodide.asm.wasm")).Hash
    if ($got -ne $wasmSha) { throw "The downloaded runtime doesn't match the expected checksum. Nothing was installed." }
    New-Item -ItemType Directory -Force -Path $dest | Out-Null
    foreach ($f in @("pyodide.js", "pyodide.asm.js", "pyodide.asm.wasm", "pyodide-lock.json")) {
        Copy-Item -Force (Join-Path $pkg $f) (Join-Path $dest $f)
    }
    # The standard library ships as a zip; the worker reads it from a base64 script, as in CS Skillbuilder.
    $b64 = [Convert]::ToBase64String([IO.File]::ReadAllBytes((Join-Path $pkg "python_stdlib.zip")))
    [IO.File]::WriteAllText((Join-Path $dest "stdlib.js"), 'self.__STDLIB_B64="' + $b64 + '";' + "`n", (New-Object Text.UTF8Encoding $false))
    Write-Host "   Python runtime installed in $dest" -ForegroundColor Green
} finally {
    Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue
}
