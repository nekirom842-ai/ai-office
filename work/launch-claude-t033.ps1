$a=New-ScheduledTaskAction -Execute 'powershell.exe' -Argument '-NoProfile -ExecutionPolicy Bypass -File C:\Users\hazam\ai-workspace\work\run-claude-t033.ps1'
Register-ScheduledTask -TaskName 'ai-office-t033-dev' -Action $a -Force | Out-Null
Start-ScheduledTask -TaskName 'ai-office-t033-dev'
Start-Sleep -Seconds 15
Get-Process claude -ErrorAction SilentlyContinue | Select-Object Id,ProcessName,StartTime | Format-List
if (Test-Path 'C:\Users\hazam\ai-workspace\runs\T033-dev.log') { 'log_exists'; (Get-Item 'C:\Users\hazam\ai-workspace\runs\T033-dev.log').Length }
if (Test-Path 'C:\Users\hazam\ai-workspace\runs\T033-dev.done') { Get-Content 'C:\Users\hazam\ai-workspace\runs\T033-dev.done' } else { 'not_done' }
