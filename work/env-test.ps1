$env:USERPROFILE, $env:HOME, $env:APPDATA, $env:LOCALAPPDATA, $env:USERNAME | Out-File C:\Users\hazam\ai-workspace\runs\env-test.log -Encoding utf8
& C:\Users\hazam\AppData\Local\agy\bin\agy.exe usage 2>&1 | Out-File C:\Users\hazam\ai-workspace\runs\env-test.log -Append -Encoding utf8
