param(
  [string]$ApiHost = "127.0.0.1",
  [int]$Port = 8000,
  [string]$Device = "chrome"
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$AppDir = Join-Path $RepoRoot "apps\wonder_app"
$ApiUrl = "http://$ApiHost`:$Port"

$EnvFile = Join-Path $RepoRoot ".env"
if (Test-Path $EnvFile) {
  Get-Content $EnvFile | ForEach-Object {
    if ($_ -match '^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=(.*)$') {
      $name = $matches[1]
      $val = $matches[2].Trim().Trim('"').Trim("'")
      if (-not [Environment]::GetEnvironmentVariable($name)) {
        [Environment]::SetEnvironmentVariable($name, $val, "Process")
      }
    }
  }
}

Write-Host "[WONDER] Menyalakan API di $ApiUrl ..." -ForegroundColor Cyan
$ApiCmd = "cd '$RepoRoot'; python -m uvicorn apps.wonder_app.wonder_api.main:app --reload --host $ApiHost --port $Port"
Start-Process powershell -ArgumentList "-NoExit", "-Command", $ApiCmd | Out-Null

Start-Sleep -Seconds 2

Write-Host "[WONDER] Menjalankan Flutter ($Device)..." -ForegroundColor Cyan
Push-Location $AppDir
try {
  flutter run -d $Device --dart-define=WONDER_API_URL=$ApiUrl
} finally {
  Pop-Location
}