@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================
echo  AIオフィス指示アプリ 起動チェック
echo ============================================
echo.
set PY=
where py >nul 2>nul && set PY=py
if not defined PY where python >nul 2>nul && set PY=python
if not defined PY (
  echo Pythonが見つかりませんでした。
  echo 公式サイトを開くので、Python 3をインストールしてください。
  echo インストール画面では「Add python.exe to PATH」にチェックを入れてください。
  start "" https://www.python.org/downloads/windows/
  pause
  exit /b 1
)
echo Pythonを確認しました。
%PY% --version
echo.
echo ブラウザで指示アプリを開きます。
echo この黒い画面は開いたままにしてください（閉じるとアプリが止まります）。
start "" http://localhost:8765/dashboard/
%PY% scripts\office_server.py 8765
pause
