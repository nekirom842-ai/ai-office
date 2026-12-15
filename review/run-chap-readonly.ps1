# T041 チャップ（Codex）読み取り専用起動テンプレート
# 使い方: powershell -NoProfile -ExecutionPolicy Bypass -File run-chap-readonly.ps1 -Prompt work\prompt-chap-probe.txt -Name chap-probe4
# 要点:
#   -s read-only                      … 書き込み不可（サンドボックス＝隔離実行で強制）
#   -c approval_policy="never"        … 承認を求めない（求めても通らないので即拒否＝権限昇格なし）
#   -c windows.sandbox="unelevated"   … 管理者権限なしの隔離方式。これが無いとコマンド起動ごとに承認要求→失敗
# 外部送信: Codex本体のモデル通信のみ。read-only サンドボックスではコマンドからのネット接続は不可。
# 削除しない: .done は上書きで状態管理（Remove-Item 不使用）
param(
  [Parameter(Mandatory=$true)][string]$Prompt,
  [Parameter(Mandatory=$true)][string]$Name
)
$ErrorActionPreference = 'Continue'
chcp 65001 | Out-Null
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$OutputEncoding = [Text.Encoding]::UTF8
Set-Location 'C:\Users\hazam\ai-workspace'
New-Item -ItemType Directory -Force -Path 'runs' | Out-Null
$done = "runs\$Name.done"
Set-Content -LiteralPath $done -Value 'running' -Encoding ascii
Get-Content -Raw -Encoding UTF8 $Prompt |
  & 'C:\Users\hazam\AppData\Roaming\npm\codex.cmd' exec `
    -s read-only `
    -c 'approval_policy="never"' `
    -c 'windows.sandbox="unelevated"' `
    --skip-git-repo-check `
    -o "work\$Name-report.md" - > "runs\$Name.log" 2>&1
$code = $LASTEXITCODE
Set-Content -LiteralPath $done -Value "exit=$code" -Encoding ascii
