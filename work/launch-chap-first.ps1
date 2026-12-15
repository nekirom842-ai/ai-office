$a=New-ScheduledTaskAction -Execute 'powershell.exe' -Argument '-NoProfile -ExecutionPolicy Bypass -File C:\Users\hazam\ai-workspace\work\run-chap-first.ps1'
Register-ScheduledTask -TaskName 'ai-office-chap-first' -Action $a -Force | Out-Null
Start-ScheduledTask -TaskName 'ai-office-chap-first'
Start-Sleep -Seconds 15
Get-Process codex,node -ErrorAction SilentlyContinue | Select-Object Id,ProcessName,StartTime | Format-List
if (Test-Path 'C:\Users\hazam\ai-workspace\runs\chap-first.done') { Get-Content 'C:\Users\hazam\ai-workspace\runs\chap-first.done' } else { 'running' }
