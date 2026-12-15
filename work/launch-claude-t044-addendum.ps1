$a=New-ScheduledTaskAction -Execute 'powershell.exe' -Argument '-NoProfile -ExecutionPolicy Bypass -File C:\Users\hazam\ai-workspace\work\run-claude-t044-addendum.ps1'
Register-ScheduledTask -TaskName 'ai-office-t044-dev-addendum' -Action $a -Force | Out-Null
Start-ScheduledTask -TaskName 'ai-office-t044-dev-addendum'
Start-Sleep -Seconds 15
Get-Process claude,powershell -ErrorAction SilentlyContinue | Select-Object Id,ProcessName,StartTime | Format-List
if (Test-Path 'C:\Users\hazam\ai-workspace\runs\T044-dev-addendum.log') { 'addendum_log:'; Get-Content 'C:\Users\hazam\ai-workspace\runs\T044-dev-addendum.log' }
if (Test-Path 'C:\Users\hazam\ai-workspace\runs\T044-dev.done') { 'first_done:'; Get-Content 'C:\Users\hazam\ai-workspace\runs\T044-dev.done' } else { 'first_not_done' }
