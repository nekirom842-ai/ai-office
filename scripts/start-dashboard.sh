#!/bin/sh
cd "$(dirname "$0")" || exit 1
echo "AIオフィス指示アプリ: http://localhost:8765/dashboard/"
python3 office_server.py 8765
