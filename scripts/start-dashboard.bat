@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo AIオフィス指示アプリを起動します: http://localhost:8765/dashboard/
start "" http://localhost:8765/dashboard/
python office_server.py 8765
pause
