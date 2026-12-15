$a=New-ScheduledTaskAction -Execute 'powershell.exe' -Argument '-NoProfile -ExecutionPolicy Bypass -File C:\Users\hazam\ai-workspace\work\run-codex-login.ps1'
Register-ScheduledTask -TaskName 'ai-office-codex-login' -Action $a -Force | Out-Null
Start-ScheduledTask -TaskName 'ai-office-codex-login'
Start-Sleep -Seconds 12
Get-Process node -ErrorAction SilentlyContinue | Select-Object Id,ProcessName,StartTime | Format-List
if (Test-Path 'C:\Users\hazam\ai-workspace\runs\codex-login.log') { Get-Content 'C:\Users\hazam\ai-workspace\runs\codex-login.log' }
if (Test-Path 'C:\Users\hazam\ai-workspace\runs\codex-login.done') { Get-Content 'C:\Users\hazam\ai-workspace\runs\codex-login.done' } else { 'not_done' }
