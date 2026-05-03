param(
  [switch]$SkipBackend,
  [switch]$SkipFrontendBuild,
  [switch]$SkipFrontendSmoke,
  [switch]$SkipScaffold
)

$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$backendDir = Join-Path $repoRoot "backend"
$frontendDir = Join-Path $repoRoot "frontend"
$scaffoldDir = Join-Path $repoRoot "packages/create-monitor-platform"

function Resolve-PythonCommand {
  $venvPython = Join-Path $backendDir ".venv\Scripts\python.exe"
  if (Test-Path $venvPython) {
    return $venvPython
  }
  return "python"
}

function Invoke-Step {
  param(
    [string]$Label,
    [string]$FilePath,
    [string[]]$Arguments,
    [string]$WorkingDirectory
  )

  Write-Host ""
  Write-Host "==> $Label" -ForegroundColor Cyan
  Write-Host "cwd: $WorkingDirectory"
  Write-Host "cmd: $FilePath $($Arguments -join ' ')"

  Push-Location $WorkingDirectory
  try {
    & $FilePath @Arguments
    if ($LASTEXITCODE -ne 0) {
      throw "$Label failed with exit code $LASTEXITCODE"
    }
  } finally {
    Pop-Location
  }
}

$pythonCommand = Resolve-PythonCommand

if (-not $SkipBackend) {
  Invoke-Step `
    -Label "Backend framework regression" `
    -FilePath $pythonCommand `
    -Arguments @(
      "-m",
      "pytest",
      "tests/unit/test_app_lifecycle.py",
      "tests/unit/test_framework_boundaries.py",
      "tests/unit/test_plugin_contracts.py",
      "tests/integration/test_platform_framework_flow.py",
      "tests/integration/test_system_workflows_api.py",
      "tests/unit/test_workflow_engine.py"
    ) `
    -WorkingDirectory $backendDir
}

if (-not $SkipFrontendBuild) {
  Invoke-Step `
    -Label "Frontend build" `
    -FilePath "npm.cmd" `
    -Arguments @("run", "build") `
    -WorkingDirectory $frontendDir
}

if (-not $SkipFrontendSmoke) {
  Invoke-Step `
    -Label "Frontend framework smoke" `
    -FilePath "npm.cmd" `
    -Arguments @("run", "test:e2e:smoke") `
    -WorkingDirectory $frontendDir
}

if (-not $SkipScaffold) {
  Invoke-Step `
    -Label "Scaffold generator regression" `
    -FilePath "npm.cmd" `
    -Arguments @("run", "test:plugin-generator") `
    -WorkingDirectory $scaffoldDir
}

Write-Host ""
Write-Host "Framework regression suite completed successfully." -ForegroundColor Green
