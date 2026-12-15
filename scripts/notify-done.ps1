# notify-done.ps1 (T021 / fuwa suggestion box) -- completion notification "receiver side" (sender stub).
# ASCII only on purpose (Windows PowerShell 5.1).
#
# State: PREPARED BUT OFF. Nothing is sent until the owner creates a webhook URL (Discord / Slack / ntfy etc.)
# and saves it in the file  config\webhook-url.txt  (one line, NOT committed to git; see .gitignore note in the report).
# Without that file this script only appends to runs\notify.log (local) and exits 0.
#
# Usage:
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\notify-done.ps1 -Task T021 -Message "done" -DryRun
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\notify-done.ps1 -Task T021 -DoneFile runs\T021-dev.done
# Hook example (end of work\run-*.ps1):
#   & "$PWD\scripts\notify-done.ps1" -Task T021 -DoneFile runs\T021-dev.done
# Payload: only task id, short status and time. Never ledger contents, file contents, paths outside the workspace or secrets.

param(
    [Parameter(Mandatory = $true)][ValidatePattern('^T\d{3,4}$')][string]$Task,
    [string]$Message = '',
    [string]$DoneFile = '',
    [ValidateSet('auto', 'discord', 'slack', 'ntfy')][string]$Kind = 'auto',
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
New-Item -ItemType Directory -Force -Path (Join-Path $root 'runs') | Out-Null
$log = Join-Path $root 'runs\notify.log'

$status = 'done'
if ($DoneFile) {
    $p = Join-Path $root $DoneFile
    if (Test-Path $p) { $status = (Get-Content $p -Raw).Trim() } else { $status = 'done-file missing' }
}
if ($Message.Length -gt 120) { $Message = $Message.Substring(0, 120) }
$text = "[AI office] $Task $status $Message " + (Get-Date -Format 'yyyy-MM-dd HH:mm')
$text = $text.Trim()

$urlFile = Join-Path $root 'config\webhook-url.txt'
$url = ''
if (Test-Path $urlFile) { $url = (Get-Content $urlFile -TotalCount 1).Trim() }

if (-not $url -or $DryRun) {
    $why = if ($DryRun) { 'dry-run' } else { 'no webhook configured' }
    Add-Content -Path $log -Value ("{0}  LOCAL ONLY ({1}): {2}" -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $why, $text) -Encoding UTF8
    Write-Output "not sent ($why): $text"
    exit 0
}
if ($url -notmatch '^https://') { Write-Output 'webhook URL must start with https:// - not sent'; exit 2 }

if ($Kind -eq 'auto') {
    if ($url -match 'discord(app)?\.com/api/webhooks') { $Kind = 'discord' }
    elseif ($url -match 'hooks\.slack\.com') { $Kind = 'slack' }
    else { $Kind = 'ntfy' }
}
try {
    switch ($Kind) {
        'discord' { Invoke-RestMethod -Uri $url -Method Post -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes((@{ content = $text } | ConvertTo-Json))) | Out-Null }
        'slack'   { Invoke-RestMethod -Uri $url -Method Post -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes((@{ text = $text } | ConvertTo-Json))) | Out-Null }
        'ntfy'    { Invoke-RestMethod -Uri $url -Method Post -ContentType 'text/plain; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes($text)) | Out-Null }
    }
    Add-Content -Path $log -Value ("{0}  SENT ({1}): {2}" -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $Kind, $text) -Encoding UTF8
    Write-Output "sent ($Kind)"
} catch {
    Add-Content -Path $log -Value ("{0}  FAILED ({1}): {2}" -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $Kind, $_.Exception.Message) -Encoding UTF8
    Write-Output 'send failed (see runs\notify.log)'; exit 1
}
