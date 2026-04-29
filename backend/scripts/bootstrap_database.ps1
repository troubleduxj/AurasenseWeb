param(
    [string]$AdminUser = "postgres",
    [string]$AdminPassword = "",
    [string]$Host = "127.0.0.1",
    [int]$Port = 5432,
    [string]$AppUser = "dm_v3_app",
    [string]$AppPassword = "DmV3_App_2026",
    [string]$Database = "device_monitor_v3_rebuild"
)

$psql = "D:\Program Files\PostgreSQL\17\bin\psql.exe"

if (-not (Test-Path $psql)) {
    throw "psql.exe not found at $psql"
}

if (-not $AdminPassword) {
    throw "Please provide -AdminPassword when running bootstrap_database.ps1"
}

$env:PGPASSWORD = $AdminPassword

$roleExists = & $psql -h $Host -p $Port -U $AdminUser -d postgres -tAc "SELECT 1 FROM pg_roles WHERE rolname = '$AppUser';"
if (-not $roleExists.Trim()) {
    & $psql -h $Host -p $Port -U $AdminUser -d postgres -c "CREATE ROLE $AppUser LOGIN PASSWORD '$AppPassword';"
} else {
    & $psql -h $Host -p $Port -U $AdminUser -d postgres -c "ALTER ROLE $AppUser WITH LOGIN PASSWORD '$AppPassword';"
}

$dbExists = & $psql -h $Host -p $Port -U $AdminUser -d postgres -tAc "SELECT 1 FROM pg_database WHERE datname = '$Database';"
if (-not $dbExists.Trim()) {
    & $psql -h $Host -p $Port -U $AdminUser -d postgres -c "CREATE DATABASE $Database OWNER $AppUser ENCODING 'UTF8';"
}

& $psql -h $Host -p $Port -U $AdminUser -d $Database -c "GRANT ALL PRIVILEGES ON DATABASE $Database TO $AppUser;"
