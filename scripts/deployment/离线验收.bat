@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

set SCRIPT_DIR=%~dp0
set PROJECT_ROOT=%SCRIPT_DIR%\..\..
set RELEASES_DIR=%PROJECT_ROOT%\releases

echo ========================================
echo DeviceMonitor 离线包验收
echo ========================================
echo.

if not exist "%RELEASES_DIR%" (
    echo [ERROR] releases 目录不存在: %RELEASES_DIR%
    pause
    exit /b 1
)

set PACKAGE_DIR=
set PACKAGE_NAME=

if "%~1"=="" (
    for /f "delims=" %%d in ('dir /b /ad /o-d "%RELEASES_DIR%\offline_deploy_*" 2^>nul') do (
        if not defined PACKAGE_NAME (
            set PACKAGE_NAME=%%d
        )
    )
) else (
    set PACKAGE_NAME=%~1
)

if not defined PACKAGE_NAME (
    echo [ERROR] 未找到任何离线发布目录，请先执行离线打包。
    pause
    exit /b 1
)

set PACKAGE_DIR=%RELEASES_DIR%\%PACKAGE_NAME%

if not exist "%PACKAGE_DIR%" (
    echo [ERROR] 指定离线包不存在: %PACKAGE_DIR%
    pause
    exit /b 1
)

set LOG_FILE=%PACKAGE_DIR%\acceptance_%date:~0,4%%date:~5,2%%date:~8,2%_%time:~0,2%%time:~3,2%%time:~6,2%.log
set LOG_FILE=%LOG_FILE: =0%

echo [INFO] 验收目录: %PACKAGE_DIR%
echo [INFO] 日志文件: %LOG_FILE%
echo [START] %date% %time% > "%LOG_FILE%"

set FAILED=0

call :check_file "VERSION_INFO.txt" "%PACKAGE_DIR%\VERSION_INFO.txt"
call :check_file "PACKAGE_MANIFEST.txt" "%PACKAGE_DIR%\PACKAGE_MANIFEST.txt"
call :check_file "CHECKSUMS.txt" "%PACKAGE_DIR%\CHECKSUMS.txt"
call :check_file "完整部署.bat" "%PACKAGE_DIR%\完整部署.bat"
call :check_file "启动前端.bat" "%PACKAGE_DIR%\启动前端.bat"
call :check_file "启动后端.bat" "%PACKAGE_DIR%\启动后端.bat"
call :check_file ".env.example" "%PACKAGE_DIR%\.env.example"
call :check_file "requirements.txt" "%PACKAGE_DIR%\requirements.txt"
call :check_dir "offline_packages" "%PACKAGE_DIR%\offline_packages"
call :check_dir "web" "%PACKAGE_DIR%\web"
call :check_file "web\\dist\\index.html" "%PACKAGE_DIR%\web\dist\index.html"

if exist "%PACKAGE_DIR%\web_node_modules.tar.gz" (
    call :log_ok "web_node_modules.tar.gz"
) else if exist "%PACKAGE_DIR%\web_node_modules.zip" (
    call :log_ok "web_node_modules.zip"
) else (
    call :log_error "前端依赖压缩包缺失"
)

call :count_dir_files "offline_packages" "%PACKAGE_DIR%\offline_packages"
call :verify_checksums "%PACKAGE_DIR%"

echo.>> "%LOG_FILE%"
if "%FAILED%"=="0" (
    echo [PASS] 离线包验收通过
    echo [PASS] 离线包验收通过>> "%LOG_FILE%"
    echo.
    echo 验收通过，可进入服务器部署步骤。
    echo 目录: %PACKAGE_DIR%
    echo 日志: %LOG_FILE%
    pause
    exit /b 0
)

echo [FAIL] 离线包验收失败，请检查日志
echo [FAIL] 离线包验收失败>> "%LOG_FILE%"
echo.
echo 目录: %PACKAGE_DIR%
echo 日志: %LOG_FILE%
pause
exit /b 1

:check_file
set LABEL=%~1
set TARGET=%~2
if exist "%TARGET%" (
    call :log_ok "%LABEL%"
    exit /b 0
)
call :log_error "%LABEL% 缺失"
exit /b 1

:check_dir
set LABEL=%~1
set TARGET=%~2
if exist "%TARGET%\" (
    call :log_ok "%LABEL%"
    exit /b 0
)
call :log_error "%LABEL% 目录缺失"
exit /b 1

:count_dir_files
set LABEL=%~1
set TARGET=%~2
if not exist "%TARGET%\" exit /b 1
for /f %%i in ('dir /b "%TARGET%" ^| find /c /v ""') do set ITEM_COUNT=%%i
echo [INFO] %LABEL% 文件数: !ITEM_COUNT!
echo [INFO] %LABEL% 文件数: !ITEM_COUNT!>> "%LOG_FILE%"
exit /b 0

:verify_checksums
set PKG=%~1

if not exist "%PKG%\CHECKSUMS.txt" exit /b 1

call :verify_hash "%PKG%\web\dist\index.html" "web\\dist\\index.html" "%PKG%\CHECKSUMS.txt"
call :verify_hash "%PKG%\requirements.txt" "requirements.txt" "%PKG%\CHECKSUMS.txt"

if exist "%PKG%\web_node_modules.tar.gz" (
    call :verify_hash "%PKG%\web_node_modules.tar.gz" "web_node_modules.tar.gz" "%PKG%\CHECKSUMS.txt"
)
if exist "%PKG%\web_node_modules.zip" (
    call :verify_hash "%PKG%\web_node_modules.zip" "web_node_modules.zip" "%PKG%\CHECKSUMS.txt"
)
exit /b 0

:verify_hash
set TARGET=%~1
set LABEL=%~2
set CHECKFILE=%~3

set EXPECTED=
for /f "usebackq delims=" %%l in (`powershell -NoProfile -Command "$lines = Get-Content -LiteralPath '%CHECKFILE%'; for ($i=0; $i -lt $lines.Length; $i++) { if ($lines[$i] -eq '[%LABEL%]') { $candidate = $lines[$i+1].Trim(); if ($candidate -match '^[0-9A-Fa-f]{64}$') { Write-Output $candidate.ToUpper(); break } } }"`) do (
    set EXPECTED=%%l
)

if not defined EXPECTED (
    call :log_error "%LABEL% 在 CHECKSUMS.txt 中未找到哈希"
    exit /b 1
)

set ACTUAL=
for /f "usebackq delims=" %%l in (`powershell -NoProfile -Command "(Get-FileHash -LiteralPath '%TARGET%' -Algorithm SHA256).Hash.ToUpper()"`) do (
    set ACTUAL=%%l
)

if /i "!EXPECTED!"=="!ACTUAL!" (
    call :log_ok "%LABEL% 哈希一致"
    exit /b 0
)

call :log_error "%LABEL% 哈希不一致"
echo [INFO] EXPECTED=!EXPECTED!>> "%LOG_FILE%"
echo [INFO] ACTUAL=!ACTUAL!>> "%LOG_FILE%"
exit /b 1

:log_ok
echo [OK] %~1
echo [OK] %~1>> "%LOG_FILE%"
exit /b 0

:log_error
echo [ERROR] %~1
echo [ERROR] %~1>> "%LOG_FILE%"
set FAILED=1
exit /b 0
