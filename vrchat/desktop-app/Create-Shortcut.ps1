# Part of E_DX's Weather Script, (c) EDX_X11. Open source under the GNU GPL v3.0: see LICENSE.
# E_DX Weather - shortcut maker (by EDX_X11)
# Makes "E_DX Weather" shortcuts on your Desktop and in the Start menu that open
# index.html in Microsoft Edge's app mode: its own window, in Edge's sandbox.
# Run it again any time you move this folder.
#
# Security checks before anything is made:
#  - index.html must match the SHA-256 fingerprint below (build.py fills it in), so a
#    changed or swapped page is refused. Sign this script (Sign App.cmd) so the
#    fingerprint itself can't be changed without Windows noticing.
#  - The Edge program must carry a valid Microsoft signature.
# The app then runs in its own Edge profile, with extensions and sync off, so
# nothing from your normal browsing can reach it.
$ErrorActionPreference = 'Stop'

$ExpectedPageHash = '276594B24E1EFA7DB5EFB17FEC8DD54EBCE2A2D9BDE1A3783DFB3CE5F8F64BE9'

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$page = Join-Path $here 'index.html'
$icon = Join-Path $here 'edx-weather.ico'
if (-not (Test-Path -LiteralPath $page)) { throw "index.html is missing from $here" }

$actual = (Get-FileHash -LiteralPath $page -Algorithm SHA256).Hash
if ($actual -ne $ExpectedPageHash) {
    throw "index.html doesn't match this release (expected $ExpectedPageHash, found $actual). Download the app again."
}

# Find Edge (it ships with Windows 10 and 11)
$edge = $null
$candidates = @()
foreach ($key in @('HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\msedge.exe',
                   'HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\msedge.exe')) {
    $value = (Get-ItemProperty -Path $key -ErrorAction SilentlyContinue).'(default)'
    if ($value) { $candidates += $value.Trim('"') }
}
$candidates += "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe"
$candidates += "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe"
foreach ($candidate in $candidates) {
    if (-not $candidate -or -not (Test-Path -LiteralPath $candidate)) { continue }
    $sig = Get-AuthenticodeSignature -LiteralPath $candidate
    if ($sig.Status -eq 'Valid' -and $sig.SignerCertificate.Subject -like '*O=Microsoft Corporation*') {
        $edge = $candidate; break
    }
    Write-Warning "Skipping $candidate : not validly signed by Microsoft."
}
if (-not $edge) { throw "No Microsoft-signed Edge was found. Open index.html in any browser instead." }

# The app's own Edge profile, separate from your normal browsing
$profileDir = Join-Path $env:LOCALAPPDATA 'EDX_X11\EDX Weather\EdgeProfile'
New-Item -ItemType Directory -Force -Path $profileDir | Out-Null

$url = ([System.Uri]$page).AbsoluteUri
$arguments = @(
    "--app=`"$url`"",
    "--user-data-dir=`"$profileDir`"",
    '--window-size=900,660',
    '--disable-extensions',
    '--disable-sync',
    '--no-first-run',
    '--no-default-browser-check'
) -join ' '

$shell = New-Object -ComObject WScript.Shell
$made = @()
foreach ($folder in @([Environment]::GetFolderPath('Desktop'),
                      [Environment]::GetFolderPath('Programs'))) {
    if (-not $folder -or -not (Test-Path -LiteralPath $folder)) { continue }
    $path = Join-Path $folder 'E_DX Weather.lnk'
    $link = $shell.CreateShortcut($path)
    $link.TargetPath = $edge
    $link.Arguments = $arguments
    $link.WorkingDirectory = $here
    $link.Description = 'E_DX Weather by EDX_X11'
    if (Test-Path -LiteralPath $icon) { $link.IconLocation = "$icon,0" }
    $link.Save()
    $made += $path
}

Write-Host ''
Write-Host 'E_DX Weather is ready. Shortcuts made:' -ForegroundColor Green
$made | ForEach-Object { Write-Host "  $_" }
Write-Host ''
Write-Host 'Tip: open it, then right-click its taskbar icon and choose "Pin to taskbar".'
