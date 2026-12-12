$ErrorActionPreference = "Continue"
$logPath = Join-Path $PSScriptRoot "..\remote-setup.log"
try { Start-Transcript -Path $logPath -Force | Out-Null } catch {}
trap { Write-Host ("エラー: " + $_.Exception.Message) -ForegroundColor Red; continue }
$pub = "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIOyr0Elv3DWXqZub7pLYyM0kw4JrAGgGXGtC4JcSxNUx hatch"
Write-Host "=== AIオフィス リモート接続セットアップ ===" -ForegroundColor Cyan
Write-Host "行うこと: OpenSSH Server有効化 / ふわの公開鍵登録 / Tailscale導入"
$ans = Read-Host "続行しますか？ (y/N)"
if ($ans.Trim().ToLower() -notin @("y","yes","ｙ")) {
  Write-Host "中止しました。半角の y を入力してください。"
  try { Stop-Transcript | Out-Null } catch {}
  try { Stop-Transcript | Out-Null } catch {}
Read-Host "Enterキーで終了"
  exit
}

Write-Host "[1/4] OpenSSH Server を確認・導入します..."
$cap = Get-WindowsCapability -Online | Where-Object Name -like "OpenSSH.Server*"
if ($cap.State -ne "Installed") {
  Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0
}
Start-Service sshd
Set-Service -Name sshd -StartupType Automatic
Write-Host ("sshd: " + (Get-Service sshd).Status)

Write-Host "[2/4] ファイアウォールをTailscale網内のみに制限します..."
if (-not (Get-NetFirewallRule -Name "OpenSSH-Server-In-TCP" -ErrorAction SilentlyContinue)) {
  New-NetFirewallRule -Name "OpenSSH-Server-In-TCP" -DisplayName "OpenSSH Server (sshd)" -Enabled True -Direction Inbound -Protocol TCP -Action Allow -LocalPort 22 | Out-Null
}
Set-NetFirewallRule -Name "OpenSSH-Server-In-TCP" -RemoteAddress "100.64.0.0/10"

Write-Host "[3/4] ふわの公開鍵を登録します..."
$adminKeys = "$env:ProgramData\ssh\administrators_authorized_keys"
New-Item -ItemType Directory -Force -Path "$env:ProgramData\ssh" | Out-Null
if (-not (Test-Path $adminKeys) -or -not (Select-String -Path $adminKeys -SimpleMatch $pub -Quiet)) {
  Add-Content -Path $adminKeys -Value $pub -Encoding ascii
}
icacls $adminKeys /inheritance:r /grant "Administrators:F" /grant "SYSTEM:F" | Out-Null
$userSsh = "$env:USERPROFILE\.ssh"
New-Item -ItemType Directory -Force -Path $userSsh | Out-Null
$userKeys = "$userSsh\authorized_keys"
if (-not (Test-Path $userKeys) -or -not (Select-String -Path $userKeys -SimpleMatch $pub -Quiet)) {
  Add-Content -Path $userKeys -Value $pub -Encoding ascii
}

Write-Host "[4/4] Tailscale を確認・導入します..."
$ts = Get-Command tailscale -ErrorAction SilentlyContinue
if (-not $ts -and (Test-Path "$env:ProgramFiles\Tailscale\tailscale.exe")) {
  $ts = "$env:ProgramFiles\Tailscale\tailscale.exe"
}
if (-not $ts) {
  if (Get-Command winget -ErrorAction SilentlyContinue) {
    winget install -e --id Tailscale.Tailscale --source winget --accept-package-agreements --accept-source-agreements
  } else {
    Write-Host "wingetがないため、公式ダウンロードページを開きます。インストールしてください。"
    Start-Process "https://tailscale.com/download/windows"
  }
}

Write-Host ""
Write-Host "=== 完了 ===" -ForegroundColor Green
Write-Host ("PC名: " + $env:COMPUTERNAME)
Write-Host ("ユーザー名: " + $env:USERNAME)
Write-Host "次に、タスクトレイのTailscaleアイコンから Log in して、自分のアカウントで接続してください。"
Write-Host "接続できたら、ふわに「Tailscale接続できた。PC名は○○、ユーザー名は○○」と伝えてください。"
try { Stop-Transcript | Out-Null } catch {}
Read-Host "Enterキーで終了"
