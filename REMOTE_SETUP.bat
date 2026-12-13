@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo AIオフィス リモート接続セットアップ
echo.
net session >nul 2>nul
if %errorlevel% neq 0 (
  echo 管理者権限が必要です。
  echo この画面を閉じて、REMOTE_SETUP.bat を右クリックし、
  echo 「管理者として実行」を選んでください。
  echo.
  pause
  exit /b 1
)
echo 管理者権限を確認しました。セットアップを開始します。
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\remote-setup.ps1"
echo.
echo 終了コード: %errorlevel%
echo 内容を確認したら何かキーを押してください。
pause >nul
