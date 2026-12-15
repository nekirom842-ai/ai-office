$env:HOME = 'C:\Users\hazam'
& C:\Users\hazam\AppData\Local\agy\bin\agy.exe usage 2>&1 | Out-File C:\Users\hazam\ai-workspace\runs\env-test2.log -Encoding utf8
