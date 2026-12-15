# backup-workspace.ps1 (T021 / fuwa suggestion box) -- zip snapshot of the office ledger and work files.
# ASCII only on purpose (Windows PowerShell 5.1).
#
# Usage (from C:\Users\hazam\ai-workspace):
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\backup-workspace.ps1                 (-> .\backups\)
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\backup-workspace.ps1 -Dest E:\ai-office-backup   (external HDD, once connected)
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\backup-workspace.ps1 -DryRun
# Never deletes anything. When more than -WarnOver backups exist it only prints a warning (cleanup = owner decision, move to archive\).
# Excluded: tools\ (re-downloadable), backups\, .git\, runs\*.log larger than 5 MB, work\claude\t021-bench\*.mp4/wav samples.
# Task Scheduler example (daily 03:30, owner sets it up):
#   schtasks /Create /TN "AIOffice-Backup" /SC DAILY /ST 03:30 /TR "powershell -NoProfile -ExecutionPolicy Bypass -File C:\Users\hazam\ai-workspace\scripts\backup-workspace.ps1"

param(
    [string]$Dest = '',
    [int]$WarnOver = 30,
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
if (-not $Dest) { $Dest = Join-Path $root 'backups' }
$include = @('tasks', 'docs', 'scripts', 'dashboard', 'work', 'review', 'done', 'deliverables', 'archive', 'runs', '.claude', 'AGENTS.md', 'CLAUDE.md', 'GEMINI.md', 'README.md')
$excludeRx = '\\(tools|backups|\.git|node_modules|__pycache__)\\|\\t021-bench\\.*\.(mp4|wav)$'

$files = foreach ($i in $include) {
    $p = Join-Path $root $i
    if (Test-Path $p -PathType Leaf) { Get-Item $p }
    elseif (Test-Path $p) { Get-ChildItem $p -Recurse -File -Force }
}
$files = @($files | Where-Object { $_.FullName -notmatch $excludeRx -and -not ($_.Extension -eq '.log' -and $_.Length -gt 5MB) -and $_.Name -notlike '*.lock' })
$mb = [math]::Round(($files | Measure-Object Length -Sum).Sum / 1MB, 1)
$name = 'ai-office-' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '.zip'
Write-Output ("backup: {0} files, {1} MB -> {2}" -f $files.Count, $mb, (Join-Path $Dest $name))
if ($DryRun) { Write-Output 'dry run: nothing written.'; exit 0 }

New-Item -ItemType Directory -Force -Path $Dest | Out-Null
Add-Type -AssemblyName System.IO.Compression, System.IO.Compression.FileSystem
$zipPath = Join-Path $Dest $name
$zip = [IO.Compression.ZipFile]::Open($zipPath, 'Create')
try {
    foreach ($f in $files) {
        $rel = $f.FullName.Substring($root.Length + 1)
        try { [void][IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip, $f.FullName, $rel, 'Optimal') }
        catch { Write-Output ('skip (in use?): ' + $rel) }
    }
} finally { $zip.Dispose() }

# integrity: ledger inside the zip must parse as JSON
$z = [IO.Compression.ZipFile]::OpenRead($zipPath)
try {
    $e = $z.GetEntry('tasks\tasks.json'); if (-not $e) { $e = $z.GetEntry('tasks/tasks.json') }
    $sr = New-Object IO.StreamReader($e.Open(), [Text.Encoding]::UTF8)
    $null = $sr.ReadToEnd() | ConvertFrom-Json; $sr.Dispose()
    Write-Output 'verify: tasks.json in backup parses OK'
} catch { Write-Output ('verify: WARNING ledger check failed: ' + $_.Exception.Message); exit 2 } finally { $z.Dispose() }

$hash = (Get-FileHash $zipPath -Algorithm SHA256).Hash
Add-Content -Path (Join-Path $Dest 'backup-index.txt') -Value ("{0}`t{1}`t{2} MB`t{3}" -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $name, $mb, $hash) -Encoding UTF8
$n = @(Get-ChildItem $Dest -Filter 'ai-office-*.zip').Count
if ($n -gt $WarnOver) { Write-Output "NOTE: $n backups in $Dest (over $WarnOver). Ask the owner before moving old ones to archive." }
Write-Output "done: $zipPath"
