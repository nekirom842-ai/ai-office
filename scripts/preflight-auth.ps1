# preflight-auth.ps1 (T019-2)
# Checks the login state of AI CLIs BEFORE launching them.
#   - Reads NO credential files, never prints credentials.
#   - Prints NO raw CLI output (it may contain account names); only a classification.
#   - Anything that cannot be verified is reported as UNKNOWN. It is never treated as OK.
#
# Usage (run from C:\Users\hazam\ai-workspace):
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\preflight-auth.ps1 -Agent claude
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\preflight-auth.ps1 -Agent agy
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\preflight-auth.ps1            (both)
# Exit codes: 0 = all OK / 1 = at least one EXPIRED (do not launch) / 2 = at least one UNKNOWN (do not launch automatically; report)
#
# The text is ASCII only on purpose: Windows PowerShell 5.1 reads BOM-less UTF-8 scripts as ANSI.

param(
    [ValidateSet('claude', 'agy', 'all')]
    [string]$Agent = 'all',
    [int]$TimeoutSec = 20
)

$ErrorActionPreference = 'Continue'

# Status commands published by each CLI. Confirm them with the steps in docs/office-workflow.md before relying on them.
#   agy usage: observed in T005 (Antigravity CLI 1.5.30) and prints "Weekly Limit Remaining NN%".
#   claude auth status: UNVERIFIED on this PC. If it does not exist, the result becomes UNKNOWN, never OK.
$checks = @{
    'claude' = @{
        Cmd          = 'claude'
        Args         = @('auth', 'status')
        OkPattern    = '(?i)"?loggedIn"?\s*:\s*true|logged in'
        NgPattern    = '(?i)not logged in|please run .*login|unauthori[sz]ed|expired|invalid api key'
        QuotaPattern = $null
    }
    'agy'    = @{
        Cmd          = 'agy'
        Args         = @('usage')
        OkPattern    = '(?i)remaining'
        NgPattern    = '(?i)not logged in|please log ?in|unauthori[sz]ed|expired|sign in required'
        QuotaPattern = '(?i)remaining[^\d\r\n]{0,30}(\d{1,3})\s*%'
    }
}

function Invoke-Probe {
    param($Spec)
    $cmd = Get-Command $Spec.Cmd -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $cmd -or -not $cmd.Source) {
        return @{ Ok = $false; Exit = $null; Text = ''; Note = 'command not found on PATH' }
    }
    $outFile = [IO.Path]::GetTempFileName()
    $errFile = [IO.Path]::GetTempFileName()
    try {
        $p = Start-Process -FilePath $cmd.Source -ArgumentList $Spec.Args -NoNewWindow -PassThru `
            -RedirectStandardOutput $outFile -RedirectStandardError $errFile
        # T021 fix (found in T019 verify): without caching the process handle, Start-Process -PassThru
        # returns ExitCode = $null after WaitForExit(ms), so every probe became UNKNOWN.
        $null = $p.Handle
        if (-not $p.WaitForExit($TimeoutSec * 1000)) {
            try { $p.Kill() } catch { }
            return @{ Ok = $false; Exit = $null; Text = ''; Note = 'timed out' }
        }
        $p.WaitForExit()
        if ($null -eq $p.ExitCode) {
            return @{ Ok = $false; Exit = $null; Text = ''; Note = 'exit code unavailable' }
        }
        $text = (Get-Content -Path $outFile -Raw -ErrorAction SilentlyContinue) + "`n" +
                (Get-Content -Path $errFile -Raw -ErrorAction SilentlyContinue)
        return @{ Ok = $true; Exit = $p.ExitCode; Text = [string]$text; Note = '' }
    } catch {
        return @{ Ok = $false; Exit = $null; Text = ''; Note = 'failed to start' }
    } finally {
        Remove-Item -Path $outFile, $errFile -Force -ErrorAction SilentlyContinue
    }
}

function Get-AuthResult {
    param([string]$Name, $Spec)
    $probe = Invoke-Probe -Spec $Spec
    $quota = 'unknown'
    if (-not $probe.Ok) {
        return @{ Name = $Name; Status = 'UNKNOWN'; Quota = $quota; Detail = $probe.Note }
    }
    $text = $probe.Text
    if ($Spec.QuotaPattern -and ($text -match $Spec.QuotaPattern)) { $quota = $Matches[1] + '%' }
    if ($text -match $Spec.NgPattern) {
        return @{ Name = $Name; Status = 'EXPIRED'; Quota = $quota; Detail = 'login required (exit ' + $probe.Exit + ')' }
    }
    if (($probe.Exit -eq 0) -and ($text -match $Spec.OkPattern)) {
        return @{ Name = $Name; Status = 'OK'; Quota = $quota; Detail = 'exit 0' }
    }
    return @{ Name = $Name; Status = 'UNKNOWN'; Quota = $quota; Detail = 'could not confirm (exit ' + $probe.Exit + ')' }
}

if ($Agent -eq 'all') { $names = @('claude', 'agy') } else { $names = @($Agent) }

$results = @()
foreach ($n in $names) {
    $results += Get-AuthResult -Name $n -Spec $checks[$n]
}

Write-Output ''
Write-Output ('Preflight auth check  ' + (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'))
foreach ($r in $results) {
    Write-Output ('  [{0,-7}] auth: {1,-8} quota: {2,-8} ({3})' -f $r.Name, $r.Status, $r.Quota, $r.Detail)
}

$expired = @($results | Where-Object { $_.Status -eq 'EXPIRED' }).Count
$unknown = @($results | Where-Object { $_.Status -eq 'UNKNOWN' }).Count
if ($expired -gt 0) {
    Write-Output 'RESULT: EXPIRED - do NOT launch. Ask the owner to log in again.'
    exit 1
}
if ($unknown -gt 0) {
    Write-Output 'RESULT: UNKNOWN - not verified. Do not treat as OK; report before launching.'
    exit 2
}
Write-Output 'RESULT: OK - safe to launch.'
exit 0
