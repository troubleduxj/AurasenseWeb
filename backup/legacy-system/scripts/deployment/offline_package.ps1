param()

$ErrorActionPreference = 'Stop'
if ($PSVersionTable.PSVersion.Major -ge 7) {
    $PSNativeCommandUseErrorActionPreference = $false
}

function Write-Step($msg) { Write-Host "[STEP] $msg" }
function Write-Info($msg) { Write-Host "[INFO] $msg" }
function Fail($msg) { Write-Host "[ERROR] $msg"; exit 1 }
function Quote-Arg([string]$Value) {
    if ($null -eq $Value) { return '""' }
    if ($Value -match '[\s"]') {
        return '"' + ($Value -replace '"', '\"') + '"'
    }
    return $Value
}
function Invoke-Process {
    param(
        [Parameter(Mandatory = $true)][string]$FilePath,
        [string[]]$Arguments = @(),
        [string]$WorkingDirectory,
        [hashtable]$Environment = @{}
    )

    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $FilePath
    $psi.Arguments = (($Arguments | ForEach-Object { Quote-Arg $_ }) -join ' ')
    if ($WorkingDirectory) { $psi.WorkingDirectory = $WorkingDirectory }
    $psi.UseShellExecute = $false
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    foreach ($key in $Environment.Keys) {
        if ($null -eq $Environment[$key]) {
            $psi.Environment.Remove($key)
        } else {
            $psi.Environment[$key] = [string]$Environment[$key]
        }
    }

    $process = New-Object System.Diagnostics.Process
    $process.StartInfo = $psi
    [void]$process.Start()
    $stdout = $process.StandardOutput.ReadToEnd()
    $stderr = $process.StandardError.ReadToEnd()
    $process.WaitForExit()

    [pscustomobject]@{
        ExitCode = $process.ExitCode
        StdOut = $stdout
        StdErr = $stderr
    }
}

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = (Resolve-Path (Join-Path $scriptDir '..\..')).Path
$releasesDir = Join-Path $projectRoot 'releases'
$webDir = Join-Path $projectRoot 'web'
$venvPython = Join-Path $projectRoot '.venv\Scripts\python.exe'
$buildLog = Join-Path $projectRoot 'offline_package_build.log'

"[START] $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" | Set-Content -Path $buildLog -Encoding UTF8

$timestamp = Get-Date -Format 'yyyyMMdd_HHmmss'
$latestTag = (& git tag --list 'v*' --sort=-v:refname 2>$null | Select-Object -First 1)
$skipAutoTag = $env:SKIP_AUTO_GIT_TAG -eq '1'
$skipGitClean = $env:SKIP_GIT_CLEAN_CHECK -eq '1'

if ($skipAutoTag) {
    $version = if ($latestTag) { $latestTag.Trim() } else { 'v0.01' }
} else {
    if (-not $latestTag) {
        $version = 'v0.01'
    } else {
        if ($latestTag -notmatch '^v?\d+(\.\d+)?$') {
            Fail "Unsupported tag format: $latestTag"
        }
        $next = [decimal]($latestTag.TrimStart('v')) + [decimal]'0.01'
        $version = 'v' + $next.ToString('0.00', [System.Globalization.CultureInfo]::InvariantCulture)
    }
}

if (-not $skipGitClean) {
    $gitStatus = & git status --porcelain 2>$null
    if ($LASTEXITCODE -ne 0) { Fail 'Current directory is not a git repository.' }
    if ($gitStatus) {
        Write-Host $gitStatus
        Fail 'Git working tree is not clean.'
    }
}

if (-not $skipAutoTag) {
    & git tag -a $version -m "Offline package $version" 2>$null
    if ($LASTEXITCODE -ne 0) { Fail "Failed to create git tag: $version" }
}

if (-not (Test-Path $venvPython)) { Fail 'Missing .venv\Scripts\python.exe' }
if (-not (Get-Command node -ErrorAction SilentlyContinue)) { Fail 'node not found' }
if (-not (Get-Command npm -ErrorAction SilentlyContinue)) { Fail 'npm not found' }
if (-not (Get-Command tar -ErrorAction SilentlyContinue)) { Fail 'tar not found' }
if (-not (Test-Path (Join-Path $webDir 'package.json'))) { Fail 'Missing web\package.json' }
if (-not (Test-Path (Join-Path $webDir 'node_modules'))) { Fail 'Missing web\node_modules' }

$nodeVersion = (& node -v).Trim()
$npmVersion = (& npm -v).Trim()
$pythonVersion = (& $venvPython --version 2>&1 | Out-String).Trim()
$nodeMajor = [int](($nodeVersion.TrimStart('v') -split '\.')[0])
if ($nodeMajor -lt 18) { Fail "Node.js 18+ required. Current: $nodeVersion" }

$esbuildExe = Get-ChildItem -Path (Join-Path $webDir 'node_modules') -Recurse -Filter 'esbuild.exe' -ErrorAction SilentlyContinue |
    Select-Object -First 1 -ExpandProperty FullName
if (-not $esbuildExe) { Fail 'Failed to locate esbuild.exe under web\node_modules' }

$esbuildCheckScript = Join-Path $env:TEMP ("dm_esbuild_check_{0}.js" -f ([guid]::NewGuid().ToString('N')))
@"
const cp = require('node:child_process');
const child = cp.spawn(process.env.ESBUILD_BINARY_PATH, ['--service=0.21.5','--ping'], { windowsHide: true, stdio: ['pipe','pipe','inherit'] });
child.on('error', err => { console.error(err.code || err.message); process.exit(1); });
child.stdout.once('data', () => { child.kill(); process.exit(0); });
setTimeout(() => { child.kill(); process.exit(1); }, 3000);
"@ | Set-Content -Path $esbuildCheckScript -Encoding UTF8
$oldEsbuild = $env:ESBUILD_BINARY_PATH
$env:ESBUILD_BINARY_PATH = $esbuildExe
$esbuildCheck = Invoke-Process -FilePath 'node' -Arguments @($esbuildCheckScript) -WorkingDirectory $projectRoot -Environment @{ ESBUILD_BINARY_PATH = $esbuildExe }
$esbuildCheckCode = $esbuildCheck.ExitCode
Remove-Item $esbuildCheckScript -Force -ErrorAction SilentlyContinue
$env:ESBUILD_BINARY_PATH = $oldEsbuild
if ($esbuildCheckCode -ne 0) {
    Fail 'esbuild spawn check failed. Current environment cannot run frontend build. Check antivirus, execution policy, or sandbox restrictions.'
}

$versionNum = $version.TrimStart('v')
$packageName = "offline_deploy_${versionNum}_$timestamp"
$packageDir = Join-Path $releasesDir $packageName
$offlinePkgDir = Join-Path $packageDir 'offline_packages'

Write-Info "Version: $version"
Write-Info "PackageDir: $packageDir"

New-Item -ItemType Directory -Force -Path $releasesDir | Out-Null
if (Test-Path $packageDir) { Remove-Item -Recurse -Force $packageDir }
New-Item -ItemType Directory -Force -Path $packageDir | Out-Null
New-Item -ItemType Directory -Force -Path $offlinePkgDir | Out-Null

@(
    "PackageName=$packageName",
    "Version=$version",
    "Timestamp=$timestamp",
    "BuildStarted=$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
) | Set-Content -Path (Join-Path $packageDir 'VERSION_INFO.txt') -Encoding UTF8

Write-Step 'Copy project files'
$copyDirs = @(
    @{ From = (Join-Path $projectRoot 'app'); To = (Join-Path $packageDir 'app') },
    @{ From = (Join-Path $projectRoot 'packages'); To = (Join-Path $packageDir 'packages') },
    @{ From = (Join-Path $projectRoot 'migrations'); To = (Join-Path $packageDir 'migrations') },
    @{ From = (Join-Path $projectRoot 'config'); To = (Join-Path $packageDir 'config') },
    @{ From = (Join-Path $webDir 'src'); To = (Join-Path $packageDir 'web\src') },
    @{ From = (Join-Path $webDir 'public'); To = (Join-Path $packageDir 'web\public') },
    @{ From = (Join-Path $webDir 'build'); To = (Join-Path $packageDir 'web\build') },
    @{ From = (Join-Path $webDir 'i18n'); To = (Join-Path $packageDir 'web\i18n') },
    @{ From = (Join-Path $webDir 'settings'); To = (Join-Path $packageDir 'web\settings') }
)
foreach ($item in $copyDirs) {
    if (Test-Path $item.From) { Copy-Item -Path $item.From -Destination $item.To -Recurse -Force }
}

$copyFiles = @(
    (Join-Path $webDir 'package.json'),
    (Join-Path $webDir 'package-lock.json'),
    (Join-Path $webDir 'pnpm-lock.yaml'),
    (Join-Path $projectRoot 'requirements.txt'),
    (Join-Path $projectRoot '.env.example'),
    (Join-Path $projectRoot 'README.md'),
    (Join-Path $projectRoot 'run.py')
)
foreach ($file in $copyFiles) {
    if (Test-Path $file) {
        $dest = if ($file.StartsWith($webDir)) { Join-Path $packageDir 'web' } else { $packageDir }
        New-Item -ItemType Directory -Force -Path $dest | Out-Null
        Copy-Item -Path $file -Destination $dest -Force
    }
}
Get-ChildItem -Path $webDir -File | Where-Object { $_.Name -match '^(.*\.(js|ts|json|html)|\.env.*)$' } | ForEach-Object {
    Copy-Item -Path $_.FullName -Destination (Join-Path $packageDir 'web') -Force
}

Write-Step 'Download python offline packages'
$requirements = Join-Path $projectRoot 'requirements.txt'
$targetPyVer = if ($env:TARGET_PYTHON_VERSION) { $env:TARGET_PYTHON_VERSION } else { '' }
if ($targetPyVer) {
    Write-Info "Downloading packages for target Python $targetPyVer (Windows x86_64)"
    & $venvPython -m pip download -r $requirements -d $offlinePkgDir --no-cache-dir --platform win_amd64 --python-version $targetPyVer --only-binary=:all:
    if ($LASTEXITCODE -ne 0) {
        Write-Info "Some binary-only downloads failed, retrying with source fallback..."
        & $venvPython -m pip download -r $requirements -d $offlinePkgDir --no-cache-dir
        if ($LASTEXITCODE -ne 0) { Fail 'pip download failed' }
    }
} else {
    Write-Info "No TARGET_PYTHON_VERSION set, downloading for current Python ($pythonVersion)"
    & $venvPython -m pip download -r $requirements -d $offlinePkgDir --no-cache-dir
    if ($LASTEXITCODE -ne 0) { Fail 'pip download failed' }
}
$offlinePkgCount = (Get-ChildItem -Path $offlinePkgDir | Measure-Object).Count

Write-Step 'Build frontend dist'
$oldEsbuild2 = $env:ESBUILD_BINARY_PATH
$env:ESBUILD_BINARY_PATH = $esbuildExe
$oldErrorPref = $ErrorActionPreference
$ErrorActionPreference = 'Continue'
Push-Location $webDir
try {
    & npm run build 2>&1 | ForEach-Object { Write-Host $_ }
    if ($LASTEXITCODE -ne 0) { Fail 'Frontend build failed' }
} finally {
    Pop-Location
    $env:ESBUILD_BINARY_PATH = $oldEsbuild2
    $ErrorActionPreference = $oldErrorPref
}
if (-not (Test-Path (Join-Path $webDir 'dist\index.html'))) { Fail 'Missing web\dist\index.html after build' }
Copy-Item -Path (Join-Path $webDir 'dist') -Destination (Join-Path $packageDir 'web') -Recurse -Force

Write-Step 'Archive frontend node_modules'
& tar -chzf (Join-Path $packageDir 'web_node_modules.tar.gz') -C $webDir node_modules
if ($LASTEXITCODE -ne 0) { Fail 'Failed to create web_node_modules.tar.gz' }

Write-Step 'Write deploy scripts'
@'
@echo off
chcp 65001 >nul
if not exist .venv (
  python -m venv .venv || exit /b 1
)
call .venv\Scripts\activate.bat
pip install --no-index --find-links=offline_packages -r requirements.txt || exit /b 1
echo Python dependencies installed.
pause
'@ | Set-Content -Path (Join-Path $packageDir '1-瀹夎Python渚濊禆.bat') -Encoding ASCII

@'
@echo off
chcp 65001 >nul
cd /d %~dp0web
if exist node_modules rmdir /s /q node_modules
tar -xzf ..\web_node_modules.tar.gz || exit /b 1
echo Frontend dependencies extracted.
pause
'@ | Set-Content -Path (Join-Path $packageDir '2-瀹夎鍓嶇渚濊禆.bat') -Encoding ASCII

@'
@echo off
chcp 65001 >nul
call "%~dp01-瀹夎Python渚濊禆.bat" || exit /b 1
call "%~dp02-瀹夎鍓嶇渚濊禆.bat" || exit /b 1
if not exist .env copy .env.example .env >nul
echo Deployment completed.
pause
'@ | Set-Content -Path (Join-Path $packageDir 'full-deploy.bat') -Encoding ASCII

@'
@echo off
chcp 65001 >nul
call .venv\Scripts\activate.bat
python run.py
'@ | Set-Content -Path (Join-Path $packageDir '鍚姩鍚庣.bat') -Encoding ASCII

@'
@echo off
chcp 65001 >nul
cd /d %~dp0web
npm run dev
'@ | Set-Content -Path (Join-Path $packageDir '鍚姩鍓嶇.bat') -Encoding ASCII

@"
DeviceMonitor offline package
Version: $version
Timestamp: $timestamp

1. Run 1-瀹夎Python渚濊禆.bat
2. Run 2-瀹夎鍓嶇渚濊禆.bat
3. Copy .env.example to .env if needed
4. Run 鍚姩鍚庣.bat and 鍚姩鍓嶇.bat
"@ | Set-Content -Path (Join-Path $packageDir 'DEPLOY_README.txt') -Encoding UTF8

Write-Step 'Write manifest and checksums'
@(
    "PackageName=$packageName",
    "Version=$version",
    "Timestamp=$timestamp",
    "BuildTime=$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')",
    "PythonVersion=$pythonVersion",
    "NodeVersion=$nodeVersion",
    "NpmVersion=$npmVersion",
    "OfflinePythonPackages=$offlinePkgCount",
    'FrontendDependencySource=workspace-web-node_modules',
    'FrontendDistSource=workspace-web-dist',
    "EsbuildBinaryPath=$esbuildExe"
) | Set-Content -Path (Join-Path $packageDir 'PACKAGE_MANIFEST.txt') -Encoding UTF8

$checksumItems = @(
    @{ Label = 'web_node_modules.tar.gz'; Path = (Join-Path $packageDir 'web_node_modules.tar.gz') },
    @{ Label = 'web\dist\index.html'; Path = (Join-Path $packageDir 'web\dist\index.html') },
    @{ Label = 'requirements.txt'; Path = (Join-Path $packageDir 'requirements.txt') },
    @{ Label = 'full-deploy.bat'; Path = (Join-Path $packageDir 'full-deploy.bat') }
)
$checksumLines = @(
    'DeviceMonitor Offline Package Checksums',
    '========================================',
    "PackageName: $packageName",
    "Version: $version",
    "Timestamp: $timestamp",
    ''
)
foreach ($item in $checksumItems) {
    if (Test-Path $item.Path) {
        $checksumLines += "[$($item.Label)]"
        $checksumLines += (Get-FileHash -Path $item.Path -Algorithm SHA256).Hash.ToUpper()
        $checksumLines += ''
    }
}
$checksumLines | Set-Content -Path (Join-Path $packageDir 'CHECKSUMS.txt') -Encoding UTF8

Write-Host '========================================'
Write-Host 'Offline package completed'
Write-Host '========================================'
Write-Host "Version: $version"
Write-Host "Package: $packageDir"
Write-Host "Manifest: $(Join-Path $packageDir 'PACKAGE_MANIFEST.txt')"
Write-Host "Checksums: $(Join-Path $packageDir 'CHECKSUMS.txt')"
exit 0
