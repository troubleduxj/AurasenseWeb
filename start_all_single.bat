@echo off
REM 集成启动脚本 - 单窗口版本
REM 所有服务在同一个窗口中启动，日志统一输出

title Device Monitor V3 - All Services

echo ========================================
echo Device Monitor V3 - Single Window Mode
echo ========================================
echo.

cd /d %~dp0

REM 激活虚拟环境
call .venv\Scripts\activate.bat

REM 运行单窗口启动脚本
python start_all_single.py

pause
