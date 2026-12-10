# Makes "E_DX Weather" shortcuts on your Desktop and in the Start menu.
# They open index.html (next to this script) in Microsoft Edge's app mode:
# its own window with no tabs or address bar, in Edge's normal sandbox.
# Run it again any time you move this folder.
$ErrorActionPreference = 'Stop'

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$page = Join-Path $here 'index.html'
$icon = Join-Path $here 'edx-weather.ico'
if (-not (Test-Path $page)) { throw "index.html is missing from $here" }

# Find Edge (it ships with Windows 10 and 11)
$edge = $null
foreach ($key in @('HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\msedge.exe',
                   'HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\msedge.exe')) {
    $value = (Get-ItemProperty -Path $key -ErrorAction SilentlyContinue).'(default)'
    if ($value -and (Test-Path $value)) { $edge = $value; break }
}
if (-not $edge) {
    foreach ($candidate in @("${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe",
                             "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe",
                             "$env:LOCALAPPDATA\Microsoft\Edge\Application\msedge.exe")) {
        if ($candidate -and (Test-Path $candidate)) { $edge = $candidate; break }
    }
}
if (-not $edge) { throw "Microsoft Edge wasn't found. Open index.html in any browser instead." }

$url = ([System.Uri]$page).AbsoluteUri
$arguments = "--app=`"$url`" --window-size=900,660"
$shell = New-Object -ComObject WScript.Shell
$made = @()
foreach ($folder in @([Environment]::GetFolderPath('Desktop'),
                      [Environment]::GetFolderPath('Programs'))) {
    if (-not $folder -or -not (Test-Path $folder)) { continue }
    $path = Join-Path $folder 'E_DX Weather.lnk'
    $link = $shell.CreateShortcut($path)
    $link.TargetPath = $edge
    $link.Arguments = $arguments
    $link.WorkingDirectory = $here
    $link.Description = 'E_DX Weather'
    if (Test-Path $icon) { $link.IconLocation = "$icon,0" }
    $link.Save()
    $made += $path
}

Write-Host ''
Write-Host 'E_DX Weather is ready. Shortcuts made:' -ForegroundColor Green
$made | ForEach-Object { Write-Host "  $_" }
Write-Host ''
Write-Host 'Tip: open it, then right-click its taskbar icon and choose "Pin to taskbar".'
