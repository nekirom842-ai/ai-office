Get-Process claude,agy -ErrorAction SilentlyContinue | Format-Table ProcessName,Id,StartTime -AutoSize
Get-ChildItem C:\Users\hazam\ai-workspace\runs | Sort-Object LastWriteTime -Descending | Select-Object -First 12 Name,Length,LastWriteTime | Format-Table -AutoSize
Get-Item C:\Users\hazam\ai-workspace\tasks\tasks.json | Select-Object LastWriteTime,Length
