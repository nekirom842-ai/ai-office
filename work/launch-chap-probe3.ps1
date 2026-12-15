$a=New-ScheduledTaskAction -Execute 'powershell.exe' -Argument '-NoProfile -ExecutionPolicy Bypass -File C:\Users\hazam\ai-workspace\work\run-chap-probe3.ps1'
Register-ScheduledTask -TaskName 'ai-office-chap-probe3' -Action $a -Force | Out-Null
Start-ScheduledTask -TaskName 'ai-office-chap-probe3'
Start-Sleep -Seconds 15
Get-Process codex,node -ErrorAction SilentlyContinue | Select-Object Id,ProcessName,StartTime | Format-List
if (Test-Path 'C:\Users\hazam\ai-workspace\runs\chap-probe3.done') { Get-Content 'C:\Users\hazam\ai-workspace\runs\chap-probe3.done' } else { 'running' }
