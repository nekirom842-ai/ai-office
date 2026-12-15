$a=New-ScheduledTaskAction -Execute 'powershell.exe' -Argument '-NoProfile -ExecutionPolicy Bypass -File C:\Users\hazam\ai-workspace\work\run-claude-t065.ps1'
Register-ScheduledTask -TaskName 'ai-office-t065-dev' -Action $a -Force | Out-Null
Start-ScheduledTask -TaskName 'ai-office-t065-dev'
Start-Sleep -Seconds 15
Get-Process claude -ErrorAction SilentlyContinue | Select-Object Id,ProcessName,StartTime | Format-List
if (Test-Path 'C:\Users\hazam\ai-workspace\runs\T065-dev.log') { 'log_exists'; (Get-Item 'C:\Users\hazam\ai-workspace\runs\T065-dev.log').Length }
if (Test-Path 'C:\Users\hazam\ai-workspace\runs\T065-dev.done') { Get-Content 'C:\Users\hazam\ai-workspace\runs\T065-dev.done' } else { 'not_done' }
