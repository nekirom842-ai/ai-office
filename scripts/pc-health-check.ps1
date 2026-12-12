# PC health check (read-only)
# Collects hardware / OS / disk health information into a text file on the Desktop.
# It does not change settings, does not delete anything, and does not send data anywhere.
# Personal files, IP addresses, MAC addresses and serial numbers are not collected.

$ErrorActionPreference = 'Continue'
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$desktop = [Environment]::GetFolderPath('Desktop')
$outFile = Join-Path $desktop ("PC-health-" + $stamp + ".txt")
$lines = New-Object System.Collections.Generic.List[string]

function Add-Line([string]$text) { $lines.Add($text) }
function Add-Section([string]$title) {
    Add-Line ''
    Add-Line ('=== ' + $title + ' ===')
}
function Add-Info([string]$label, $value) {
    if ($null -eq $value -or "$value" -eq '') { $value = '(unknown)' }
    Add-Line ($label + ': ' + $value)
}
function Format-GB($bytes) {
    if ($null -eq $bytes) { return '(unknown)' }
    return ('{0:N1} GB' -f ($bytes / 1GB))
}

Add-Line 'PC HEALTH CHECK REPORT'
Add-Line ('Generated: ' + (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'))

# --- OS ---
Add-Section 'OS'
try {
    $os = Get-CimInstance Win32_OperatingSystem
    Add-Info 'OS' $os.Caption
    Add-Info 'Version' $os.Version
    Add-Info 'Build' $os.BuildNumber
    Add-Info 'Architecture' $os.OSArchitecture
    $uptime = (Get-Date) - $os.LastBootUpTime
    Add-Info 'Last boot' $os.LastBootUpTime
    Add-Info 'Uptime' ('{0} days {1} hours' -f $uptime.Days, $uptime.Hours)
    Add-Info 'Free RAM' (Format-GB ($os.FreePhysicalMemory * 1KB))
    Add-Info 'Total visible RAM' (Format-GB ($os.TotalVisibleMemorySize * 1KB))
} catch { Add-Line ('OS check failed: ' + $_.Exception.Message) }

try {
    $cs = Get-CimInstance Win32_ComputerSystem
    Add-Info 'PC maker' $cs.Manufacturer
    Add-Info 'PC model' $cs.Model
    Add-Info 'Total physical RAM' (Format-GB $cs.TotalPhysicalMemory)
} catch {}

try {
    $board = Get-CimInstance Win32_BaseBoard
    Add-Info 'Motherboard' ($board.Manufacturer + ' ' + $board.Product)
} catch {}

# --- CPU ---
Add-Section 'CPU'
try {
    Get-CimInstance Win32_Processor | ForEach-Object {
        Add-Info 'CPU' $_.Name
        Add-Info 'Cores / Threads' ("$($_.NumberOfCores) / $($_.NumberOfLogicalProcessors)")
        Add-Info 'Max clock' ("$($_.MaxClockSpeed) MHz")
        Add-Info 'Current load' ("$($_.LoadPercentage) %")
    }
} catch { Add-Line ('CPU check failed: ' + $_.Exception.Message) }

# --- RAM modules ---
Add-Section 'RAM MODULES'
try {
    $mods = Get-CimInstance Win32_PhysicalMemory
    Add-Info 'Module count' $mods.Count
    $i = 1
    foreach ($m in $mods) {
        Add-Line ("Slot {0}: {1}, {2} MHz, maker {3}" -f $i, (Format-GB $m.Capacity), $m.Speed, $m.Manufacturer)
        $i++
    }
} catch { Add-Line ('RAM check failed: ' + $_.Exception.Message) }

# --- GPU ---
Add-Section 'GPU'
try {
    Get-CimInstance Win32_VideoController | ForEach-Object {
        Add-Info 'GPU' $_.Name
        Add-Info 'Driver version' $_.DriverVersion
        Add-Info 'Driver date' $_.DriverDate
        Add-Info 'Resolution' ("$($_.CurrentHorizontalResolution) x $($_.CurrentVerticalResolution) @ $($_.CurrentRefreshRate) Hz")
    }
} catch { Add-Line ('GPU check failed: ' + $_.Exception.Message) }

# nvidia-smi gives accurate VRAM and temperature
$nvsmi = $null
$candidates = @(
    "$env:SystemRoot\System32\nvidia-smi.exe",
    "$env:ProgramFiles\NVIDIA Corporation\NVSMI\nvidia-smi.exe"
)
foreach ($c in $candidates) { if (Test-Path $c) { $nvsmi = $c; break } }
if (-not $nvsmi) {
    $cmd = Get-Command nvidia-smi -ErrorAction SilentlyContinue
    if ($cmd) { $nvsmi = $cmd.Source }
}
if ($nvsmi) {
    Add-Line '-- nvidia-smi --'
    try {
        $q = & $nvsmi --query-gpu=name,memory.total,memory.used,temperature.gpu,power.draw,driver_version --format=csv,noheader 2>&1
        foreach ($row in $q) { Add-Line ("GPU detail: " + $row) }
    } catch { Add-Line ('nvidia-smi failed: ' + $_.Exception.Message) }
} else {
    Add-Line 'nvidia-smi: not found'
}

# --- Disks ---
Add-Section 'PHYSICAL DISKS'
try {
    Get-PhysicalDisk | ForEach-Object {
        Add-Line ("Disk: {0} | {1} | {2} | bus {3} | health {4} | status {5}" -f `
            $_.FriendlyName, $_.MediaType, (Format-GB $_.Size), $_.BusType, $_.HealthStatus, $_.OperationalStatus)
        try {
            $rel = $_ | Get-StorageReliabilityCounter -ErrorAction Stop
            Add-Line ("  Reliability: wear {0}%, temp {1}C, read errors {2}, write errors {3}, power-on hours {4}" -f `
                $rel.Wear, $rel.Temperature, $rel.ReadErrorsTotal, $rel.WriteErrorsTotal, $rel.PowerOnHours)
        } catch {
            Add-Line '  Reliability: (not available without admin rights or unsupported)'
        }
    }
} catch { Add-Line ('Disk check failed: ' + $_.Exception.Message) }

Add-Section 'VOLUMES'
try {
    Get-Volume | Where-Object { $_.DriveLetter } | ForEach-Object {
        $freePct = if ($_.Size -gt 0) { [math]::Round(100 * $_.SizeRemaining / $_.Size, 1) } else { 0 }
        Add-Line ("{0}: total {1}, free {2} ({3}%), health {4}, file system {5}" -f `
            $_.DriveLetter, (Format-GB $_.Size), (Format-GB $_.SizeRemaining), $freePct, $_.HealthStatus, $_.FileSystem)
    }
} catch { Add-Line ('Volume check failed: ' + $_.Exception.Message) }

# --- Network (no IP / MAC collected) ---
Add-Section 'NETWORK ADAPTERS'
try {
    Get-NetAdapter -Physical | ForEach-Object {
        Add-Line ("{0}: {1}, link speed {2}" -f $_.Name, $_.Status, $_.LinkSpeed)
    }
} catch { Add-Line ('Network check failed: ' + $_.Exception.Message) }

# --- Security / updates ---
Add-Section 'SECURITY AND UPDATES'
try {
    $mp = Get-MpComputerStatus
    Add-Info 'Defender antivirus enabled' $mp.AntivirusEnabled
    Add-Info 'Defender real-time protection' $mp.RealTimeProtectionEnabled
    Add-Info 'Defender signature updated' $mp.AntivirusSignatureLastUpdated
} catch { Add-Line 'Defender status: (not available)' }

try {
    Get-NetFirewallProfile | ForEach-Object {
        Add-Line ("Firewall {0}: enabled={1}" -f $_.Name, $_.Enabled)
    }
} catch {}

try {
    $hotfix = Get-HotFix | Sort-Object InstalledOn -Descending | Select-Object -First 1
    if ($hotfix) { Add-Info 'Latest Windows update installed' ("{0} on {1}" -f $hotfix.HotFixID, $hotfix.InstalledOn) }
} catch {}

$pendingReboot = $false
if (Test-Path 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Component Based Servicing\RebootPending') { $pendingReboot = $true }
if (Test-Path 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\WindowsUpdate\Auto Update\RebootRequired') { $pendingReboot = $true }
Add-Info 'Pending reboot' $pendingReboot

try { Add-Info 'Secure Boot' (Confirm-SecureBootUEFI) } catch { Add-Line 'Secure Boot: (unknown)' }
try {
    $tpm = Get-Tpm
    Add-Info 'TPM present / ready' ("$($tpm.TpmPresent) / $($tpm.TpmReady)")
} catch { Add-Line 'TPM: (unknown)' }

try {
    $scheme = powercfg /getactivescheme
    Add-Line ('Power plan: ' + ($scheme -join ' '))
} catch {}

# --- Recent system errors (counts only, no message bodies) ---
Add-Section 'SYSTEM ERRORS LAST 7 DAYS'
try {
    $since = (Get-Date).AddDays(-7)
    $events = Get-WinEvent -FilterHashtable @{ LogName = 'System'; Level = 1, 2; StartTime = $since } -ErrorAction Stop
    Add-Info 'Critical/Error count' $events.Count
    $events | Group-Object ProviderName, Id | Sort-Object Count -Descending | Select-Object -First 10 | ForEach-Object {
        Add-Line ("  {0} x {1}" -f $_.Count, $_.Name)
    }
} catch {
    Add-Line 'Event log: (no events found or not readable)'
}

# --- Heavy processes right now ---
Add-Section 'TOP PROCESSES BY MEMORY'
try {
    Get-Process | Sort-Object WorkingSet64 -Descending | Select-Object -First 10 | ForEach-Object {
        Add-Line ("{0}: {1:N0} MB" -f $_.ProcessName, ($_.WorkingSet64 / 1MB))
    }
} catch {}

Add-Line ''
Add-Line 'END OF REPORT'

$lines | Set-Content -Path $outFile -Encoding UTF8
Write-Host ''
Write-Host 'Done. Report saved to:'
Write-Host $outFile
Write-Host 'Opening the report in Notepad...'
Start-Process notepad.exe $outFile
