$a=New-ScheduledTaskAction -Execute 'powershell.exe' -Argument '-NoProfile -ExecutionPolicy Bypass -File C:\Users\hazam\ai-workspace\work\run-chap-probe2.ps1'
Register-ScheduledTask -TaskName 'ai-office-chap-probe2' -Action $a -Force | Out-Null
Start-ScheduledTask -TaskName 'ai-office-chap-probe2'
Start-Sleep -Seconds 15
Get-Process codex,node -ErrorAction SilentlyContinue | Select-Object Id,ProcessName,StartTime | Format-List
if (Test-Path 'C:\Users\hazam\ai-workspace\runs\chap-probe2.done') { Get-Content 'C:\Users\hazam\ai-workspace\runs\chap-probe2.done' } else { 'running' }
