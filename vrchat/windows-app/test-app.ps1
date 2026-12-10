# Part of EDX Live Weather, (c) EDX_X11. Open source under the GNU GPL v3.0: see LICENSE.
#
# Tests the built Windows app for real, on Windows. GitHub runs it after every build,
# and you can run it yourself after `npm run build` and collecting the files into out\:
#
#     pwsh -File .\test-app.ps1
#
# It checks the files, starts the app, forces the "something went missing" error box,
# installs and uninstalls the MSI and the setup .exe, and saves screenshots of each step.
# The installer tests change your PC (they install and then remove the app), so on your
# own PC you can skip them with -SkipInstallers.

param(
    [string]$OutDir = "out",
    [string]$ShotDir = "test-screenshots",
    [switch]$SkipInstallers
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$AppTitle = "EDX Live Weather"
$ErrorTitle = "EDX Live Weather: something went missing"
$Product = "EDX Live Weather"
$Version = (Get-Content src-tauri/tauri.conf.json -Raw | ConvertFrom-Json).version
$script:Failures = New-Object System.Collections.Generic.List[string]
$script:Passes = 0

function Pass([string]$m) { Write-Host "PASS  $m" -ForegroundColor Green; $script:Passes++ }
function Fail([string]$m) { Write-Host "FAIL  $m" -ForegroundColor Red; $script:Failures.Add($m) }
function Info([string]$m) { Write-Host "      $m" }
function Section([string]$m) { Write-Host ""; Write-Host "== $m ==" -ForegroundColor Cyan }

Add-Type -AssemblyName System.Windows.Forms, System.Drawing
New-Item -ItemType Directory $ShotDir -Force | Out-Null

function Save-Screenshot([string]$name) {
    try {
        $b = [System.Windows.Forms.SystemInformation]::VirtualScreen
        $bmp = New-Object System.Drawing.Bitmap $b.Width, $b.Height
        $g = [System.Drawing.Graphics]::FromImage($bmp)
        $g.CopyFromScreen($b.Left, $b.Top, 0, 0, $bmp.Size)
        $bmp.Save((Join-Path $ShotDir "$name.png"), [System.Drawing.Imaging.ImageFormat]::Png)
        $g.Dispose(); $bmp.Dispose()
        Info "screenshot saved: $ShotDir\$name.png"
    } catch { Info "couldn't take a screenshot: $_" }
}

# Waits until the process shows one of the given window titles. Returns the title,
# "" if none appeared in time, or $null if the process ended.
function Wait-ForTitle($proc, [string[]]$titles, [int]$seconds) {
    $end = (Get-Date).AddSeconds($seconds)
    while ((Get-Date) -lt $end) {
        $proc.Refresh()
        if ($proc.HasExited) { return $null }
        if ($titles -contains $proc.MainWindowTitle) { return $proc.MainWindowTitle }
        Start-Sleep -Milliseconds 500
    }
    $proc.Refresh()
    if ($proc.HasExited) { return $null }
    return $proc.MainWindowTitle
}

function Stop-App($proc) {
    if ($proc -and -not $proc.HasExited) { Stop-Process -Id $proc.Id -Force -ErrorAction SilentlyContinue }
    Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.Path -like "*EDX*Weather*" -or $_.ProcessName -like "edx-live-weather*" } |
        Stop-Process -Force -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 1
}

# Starts an exe and checks that the board window (not the error box) appears and stays up.
function Test-Launch([string]$exe, [string]$label) {
    $proc = $null
    try {
        $proc = Start-Process -FilePath $exe -PassThru
        $title = Wait-ForTitle $proc @($AppTitle, $ErrorTitle) 45
        if ($null -eq $title) { Fail "$label`: the app closed by itself (exit code $($proc.ExitCode))"; return }
        if ($title -eq $ErrorTitle) { Save-Screenshot "$label-error"; Fail "$label`: showed the 'something went missing' box"; return }
        if ($title -ne $AppTitle) { Save-Screenshot "$label-no-window"; Fail "$label`: no '$AppTitle' window appeared (title seen: '$title')"; return }
        Pass "$label`: the '$AppTitle' window opened"
        Start-Sleep -Seconds 12     # give the board time to load the live weather
        $proc.Refresh()
        if ($proc.HasExited) { Fail "$label`: the app closed after opening (exit code $($proc.ExitCode))"; return }
        Pass "$label`: still running after loading the weather"
        $mb = [math]::Round($proc.WorkingSet64 / 1MB)
        Info "memory: $mb MB (app process only; WebView2 runs in its own processes)"
        Save-Screenshot "$label-running"
    } catch {
        Fail "$label`: $_"
    } finally {
        Stop-App $proc
    }
}

function Get-UninstallEntry {
    $keys = @(
        "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*",
        "HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*",
        "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*"
    )
    Get-ItemProperty $keys -ErrorAction SilentlyContinue | Where-Object { $_.DisplayName -eq $Product }
}

function Find-InstalledExe {
    foreach ($dir in @("$env:ProgramFiles\$Product", "$env:LOCALAPPDATA\$Product", "$env:LOCALAPPDATA\Programs\$Product")) {
        if (Test-Path $dir) {
            $exe = Get-ChildItem $dir -Filter *.exe -File | Where-Object { $_.Name -notlike "uninstall*" } | Select-Object -First 1
            if ($exe) { return $exe.FullName }
        }
    }
    return $null
}

function Find-StartMenuShortcut {
    $dirs = @("$env:APPDATA\Microsoft\Windows\Start Menu\Programs", "$env:ProgramData\Microsoft\Windows\Start Menu\Programs")
    Get-ChildItem $dirs -Recurse -Filter *.lnk -ErrorAction SilentlyContinue | Where-Object { $_.BaseName -like "*$Product*" } | Select-Object -First 1
}

function Wait-Until([scriptblock]$check, [int]$seconds) {
    $end = (Get-Date).AddSeconds($seconds)
    while ((Get-Date) -lt $end) { if (& $check) { return $true }; Start-Sleep -Milliseconds 500 }
    return [bool](& $check)
}

$portable = Join-Path $OutDir "EDX-Live-Weather_${Version}_x64_portable.exe"
$msi      = Join-Path $OutDir "EDX-Live-Weather_${Version}_x64.msi"
$setup    = Join-Path $OutDir "EDX-Live-Weather_${Version}_x64-setup.exe"

# ---------------------------------------------------------------------------------
Section "1. The files"
foreach ($f in @($portable, $msi, $setup)) {
    if (Test-Path $f) {
        $size = (Get-Item $f).Length
        if ($size -gt 100KB -and $size -lt 40MB) { Pass ("{0} ({1:N1} MB)" -f (Split-Path $f -Leaf), ($size / 1MB)) }
        else { Fail ("{0} has an odd size: {1:N0} bytes" -f (Split-Path $f -Leaf), $size) }
    } else { Fail "missing: $f" }
}
$sig = Get-AuthenticodeSignature $portable -ErrorAction SilentlyContinue
if ($sig) { Info "signature: $($sig.Status) (unsigned builds are expected unless you signed them)" }

# ---------------------------------------------------------------------------------
Section "2. The board page is the same as the Edge app's"
$built = Join-Path "dist" "index.html"
$source = Join-Path ".." "desktop-app\index.html"
if ((Test-Path $built) -and (Test-Path $source)) {
    if ((Get-FileHash $built).Hash -eq (Get-FileHash $source).Hash) { Pass "dist\index.html matches desktop-app\index.html" }
    else { Fail "the app's page differs from desktop-app\index.html" }
} else { Fail "couldn't find dist\index.html or desktop-app\index.html" }

# ---------------------------------------------------------------------------------
Section "3. The portable app starts and shows the board"
if (Test-Path $portable) { Test-Launch $portable "portable" }

# ---------------------------------------------------------------------------------
Section "4. A missing WebView2 shows the friendly error box"
# Point WebView2 at a folder that doesn't exist: the same as WebView2 being missing.
if (Test-Path $portable) {
    $proc = $null
    $old = $env:WEBVIEW2_BROWSER_EXECUTABLE_FOLDER
    try {
        $env:WEBVIEW2_BROWSER_EXECUTABLE_FOLDER = "C:\EDX-test-no-webview2-here"
        $proc = Start-Process -FilePath $portable -PassThru
        $title = Wait-ForTitle $proc @($ErrorTitle, $AppTitle) 45
        Save-Screenshot "missing-webview2"
        if ($title -eq $ErrorTitle) { Pass "showed '$ErrorTitle'" }
        elseif ($null -eq $title) { Fail "the app closed without showing the error box (exit code $($proc.ExitCode))" }
        else { Fail "expected the error box, saw: '$title'" }
    } catch { Fail "error box test: $_" }
    finally {
        $env:WEBVIEW2_BROWSER_EXECUTABLE_FOLDER = $old
        Stop-App $proc
    }
}

if ($SkipInstallers) {
    Info "installer tests skipped (-SkipInstallers)"
} else {
    # -----------------------------------------------------------------------------
    Section "5. The MSI installs, runs and uninstalls"
    if (Test-Path $msi) {
        try {
            $p = Start-Process msiexec.exe -ArgumentList "/i `"$((Resolve-Path $msi).Path)`" /qn /norestart /l*v `"$ShotDir\msi-install.log`"" -Wait -PassThru
            if ($p.ExitCode -eq 0) { Pass "MSI installed silently" } else { Fail "MSI install exit code $($p.ExitCode) (see msi-install.log)" }
            $entry = Get-UninstallEntry
            if ($entry) {
                Pass "shows in Settings > Apps as '$($entry.DisplayName)' $($entry.DisplayVersion)"
                if ($entry.DisplayVersion -like "$Version*") { Pass "version is $Version" } else { Fail "version is '$($entry.DisplayVersion)', expected $Version" }
                if ($entry.Publisher -eq "EDX_X11") { Pass "publisher is EDX_X11" } else { Fail "publisher is '$($entry.Publisher)', expected EDX_X11" }
            } else { Fail "MSI: no 'EDX Live Weather' entry in Settings > Apps" }
            if (Find-StartMenuShortcut) { Pass "Start menu shortcut created" } else { Fail "MSI: no Start menu shortcut" }
            $exe = Find-InstalledExe
            if ($exe) { Info "installed at $exe"; Test-Launch $exe "msi-installed" } else { Fail "MSI: couldn't find the installed app" }

            $p = Start-Process msiexec.exe -ArgumentList "/x `"$((Resolve-Path $msi).Path)`" /qn /norestart /l*v `"$ShotDir\msi-uninstall.log`"" -Wait -PassThru
            if ($p.ExitCode -eq 0) { Pass "MSI uninstalled silently" } else { Fail "MSI uninstall exit code $($p.ExitCode)" }
            if (-not (Get-UninstallEntry)) { Pass "removed from Settings > Apps" } else { Fail "still listed after uninstall" }
            if (-not (Find-InstalledExe)) { Pass "app files removed" } else { Fail "app files left after uninstall" }
        } catch { Fail "MSI test: $_" }
    }

    # -----------------------------------------------------------------------------
    Section "6. The setup .exe installs (no admin), runs and uninstalls"
    if (Test-Path $setup) {
        try {
            $p = Start-Process $setup -ArgumentList "/S" -Wait -PassThru
            if ($p.ExitCode -eq 0) { Pass "setup .exe installed silently" } else { Fail "setup .exe exit code $($p.ExitCode)" }
            $ok = Wait-Until { [bool](Get-UninstallEntry) } 30
            $entry = Get-UninstallEntry
            if ($ok) {
                Pass "shows in Settings > Apps as '$($entry.DisplayName)' $($entry.DisplayVersion)"
                if ($entry.PSPath -like "*HKEY_CURRENT_USER*") { Pass "installed for the current user only (no admin needed)" }
                else { Fail "installed machine-wide, expected per-user" }
            } else { Fail "setup .exe: no 'EDX Live Weather' entry in Settings > Apps" }
            if (Find-StartMenuShortcut) { Pass "Start menu shortcut created" } else { Fail "setup .exe: no Start menu shortcut" }
            $exe = Find-InstalledExe
            if ($exe) { Info "installed at $exe"; Test-Launch $exe "setup-installed" } else { Fail "setup .exe: couldn't find the installed app" }

            if ($entry -and $entry.UninstallString) {
                $un = ($entry.UninstallString -replace '^"([^"]+)".*$', '$1')
                Start-Process $un -ArgumentList "/S" -Wait | Out-Null
                # NSIS uninstallers hand over to a temporary copy, so wait for the result.
                if (Wait-Until { -not (Get-UninstallEntry) } 60) { Pass "uninstalled silently and removed from Settings > Apps" }
                else { Fail "still listed after uninstall" }
                if (Wait-Until { -not (Find-InstalledExe) } 30) { Pass "app files removed" } else { Fail "app files left after uninstall" }
            } else { Fail "setup .exe: no uninstaller registered" }
        } catch { Fail "setup .exe test: $_" }
    }
}

# ---------------------------------------------------------------------------------
Section "Result"
Write-Host "$($script:Passes) passed, $($script:Failures.Count) failed"
if ($script:Failures.Count -gt 0) {
    $script:Failures | ForEach-Object { Write-Host "  - $_" -ForegroundColor Red }
    exit 1
}
Write-Host "All good. No buggies." -ForegroundColor Green
