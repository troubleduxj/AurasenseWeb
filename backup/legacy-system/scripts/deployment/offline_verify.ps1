param(
    [string]$PackageName
)

$ErrorActionPreference = 'Stop'

function Fail($msg) { Write-Host "[ERROR] $msg"; exit 1 }
function Ok($msg) { Write-Host "[OK] $msg" }

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = (Resolve-Path (Join-Path $scriptDir '..\..')).Path
$releasesDir = Join-Path $projectRoot 'releases'

if (-not (Test-Path $releasesDir)) { Fail "Missing releases directory: $releasesDir" }

if (-not $PackageName) {
    $PackageName = Get-ChildItem -Path $releasesDir -Directory -Filter 'offline_deploy_*' |
        Sort-Object Name -Descending |
        Select-Object -First 1 -ExpandProperty Name
}
if (-not $PackageName) { Fail 'No offline package found.' }

$packageDir = Join-Path $releasesDir $PackageName
if (-not (Test-Path $packageDir)) { Fail "Package not found: $packageDir" }

$requiredFiles = @(
    'VERSION_INFO.txt',
    'PACKAGE_MANIFEST.txt',
    'CHECKSUMS.txt',
    'full-deploy.bat',
    '1-install-python-deps.bat',
    '2-install-frontend-deps.bat',
    'start-backend.bat',
    'start-frontend.bat',
    '.env.example',
    'requirements.txt',
    'run.py',
    'web\dist\index.html',
    'web\vite.config.js',
    'web\tsconfig.json',
    'web_node_modules.tar.gz'
)

$failed = $false
foreach ($file in $requiredFiles) {
    $path = Join-Path $packageDir $file
    if (Test-Path $path) {
        Ok $file
    } else {
        Write-Host "[ERROR] $file"
        $failed = $true
    }
}

$requiredDirs = @('offline_packages', 'web', 'app', 'config')
foreach ($dir in $requiredDirs) {
    $path = Join-Path $packageDir $dir
    if (Test-Path $path) {
        Ok $dir
    } else {
        Write-Host "[ERROR] $dir"
        $failed = $true
    }
}

$checksumFile = Join-Path $packageDir 'CHECKSUMS.txt'
if (Test-Path $checksumFile) {
    $lines = Get-Content -Path $checksumFile
    $targets = @(
        @{ Label = 'web_node_modules.tar.gz'; Path = (Join-Path $packageDir 'web_node_modules.tar.gz') },
        @{ Label = 'web\dist\index.html'; Path = (Join-Path $packageDir 'web\dist\index.html') },
        @{ Label = 'requirements.txt'; Path = (Join-Path $packageDir 'requirements.txt') }
    )
    foreach ($target in $targets) {
        if (-not (Test-Path $target.Path)) { continue }
        $index = [Array]::IndexOf($lines, "[$($target.Label)]")
        if ($index -lt 0 -or $index + 1 -ge $lines.Length) {
            Write-Host "[ERROR] Missing checksum entry: $($target.Label)"
            $failed = $true
            continue
        }
        $expected = $lines[$index + 1].Trim().ToUpper()
        $actual = (Get-FileHash -Path $target.Path -Algorithm SHA256).Hash.ToUpper()
        if ($expected -eq $actual) {
            Ok "$($target.Label) hash"
        } else {
            Write-Host "[ERROR] $($target.Label) hash mismatch"
            $failed = $true
        }
    }
}

if ($failed) {
    Fail 'Offline package verification failed.'
}

Write-Host '[PASS] Offline package verification passed.'
exit 0
