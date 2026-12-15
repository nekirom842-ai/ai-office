$a=New-ScheduledTaskAction -Execute 'powershell.exe' -Argument '-NoProfile -ExecutionPolicy Bypass -File C:\Users\hazam\ai-workspace\work\run-chap-probe.ps1'
Register-ScheduledTask -TaskName 'ai-office-chap-probe' -Action $a -Force | Out-Null
Start-ScheduledTask -TaskName 'ai-office-chap-probe'
Start-Sleep -Seconds 15
Get-Process codex,node -ErrorAction SilentlyContinue | Select-Object Id,ProcessName,StartTime | Format-List
if (Test-Path 'C:\Users\hazam\ai-workspace\runs\chap-probe.done') { Get-Content 'C:\Users\hazam\ai-workspace\runs\chap-probe.done' } else { 'running' }
