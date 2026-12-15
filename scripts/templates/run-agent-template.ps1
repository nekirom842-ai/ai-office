# run-agent-template.ps1 (T033 / suggestion box ID3, ID14, ID8, ID22-23, ID32)
# Template for the supervisor's non-interactive launch scripts (work\run-claude-tNNN.ps1).
# Copy it, replace TASK/AGENT/PROMPT, keep the order of the checks:
#   1. verify-allowlist.py : allowlisted scripts unchanged since the supervisor reviewed them (ID22/23)
#   2. preflight-auth.ps1  : CLI login is valid (ID3/14). EXPIRED or UNKNOWN -> do not launch
#   3. run the agent, record elapsed minutes (ID32: usage)
#   4. notify-done.ps1     : log / webhook when finished (ID8; sends only if config\webhook-url.txt exists)
# ASCII only on purpose: Windows PowerShell 5.1 reads BOM-less UTF-8 scripts as ANSI.

$Task   = 'T0XX'                                   # <- replace
$Agent  = 'claude'                                 # claude | agy
$Prompt = 'work\prompt-claude-t0xx.txt'            # <- replace
$Tag    = 'dev'                                    # runs\<Task>-<Tag>.log / .done

$ErrorActionPreference = 'Continue'
chcp 65001 | Out-Null
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$OutputEncoding = [Text.Encoding]::UTF8
Set-Location 'C:\Users\hazam\ai-workspace'
New-Item -ItemType Directory -Force -Path 'runs' | Out-Null
$logFile  = "runs\$Task-$Tag.log"
$doneFile = "runs\$Task-$Tag.done"

function Stop-Launch([string]$why, [int]$code) {
    Set-Content -LiteralPath $doneFile -Value ("exit=$code not-launched: " + $why) -Encoding ascii
    & powershell -NoProfile -ExecutionPolicy Bypass -File scripts\notify-done.ps1 -Task $Task -DoneFile $doneFile -Message ("not launched: " + $why)
    exit $code
}

# 1. allowlisted scripts unchanged?
python -I scripts\verify-allowlist.py > "runs\$Task-$Tag.preflight.log" 2>&1
if ($LASTEXITCODE -ne 0) { Stop-Launch 'allowlisted script changed (git diff, then verify-allowlist.py --update)' 10 }

# 2. login valid?
& powershell -NoProfile -ExecutionPolicy Bypass -File scripts\preflight-auth.ps1 -Agent $Agent >> "runs\$Task-$Tag.preflight.log" 2>&1
if ($LASTEXITCODE -ne 0) { Stop-Launch ('preflight-auth exit ' + $LASTEXITCODE + ' (1=expired, 2=unknown)') (10 + $LASTEXITCODE) }

# 3. run
$text  = Get-Content -LiteralPath $Prompt -Encoding UTF8 -Raw
$start = Get-Date
if ($Agent -eq 'claude') {
    & 'C:\Users\hazam\.local\bin\claude.exe' -p $text --permission-mode acceptEdits > $logFile 2>&1
} else {
    Stop-Launch 'agent launch line not filled in for this agent' 20
}
$code = $LASTEXITCODE
$min  = [math]::Round(((Get-Date) - $start).TotalMinutes, 1)
Set-Content -LiteralPath $doneFile -Value ("exit=$code minutes=$min") -Encoding ascii

# 3b. usage record (time only; token/quota numbers are added by the supervisor if known)
python scripts\append-ledger.py --task $Task --agent $Agent --field usage --content ("time ${min}min exit=$code (auto)") >> "runs\$Task-$Tag.preflight.log" 2>&1

# 4. notify
& powershell -NoProfile -ExecutionPolicy Bypass -File scripts\notify-done.ps1 -Task $Task -DoneFile $doneFile
