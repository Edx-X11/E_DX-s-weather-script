@echo off
rem Makes the E_DX Weather shortcuts (by EDX_X11).
rem If the script is signed it runs with AllSigned: Windows refuses it if anyone changed it.
powershell -NoProfile -Command "exit [int]((Get-AuthenticodeSignature -LiteralPath '%~dp0Create-Shortcut.ps1').Status -ne 'Valid')"
if %errorlevel%==0 (
  powershell -NoProfile -ExecutionPolicy AllSigned -File "%~dp0Create-Shortcut.ps1"
) else (
  echo Create-Shortcut.ps1 isn't signed yet, or was changed after signing.
  echo Run "Sign App.cmd" first to sign it as EDX_X11.
  echo.
  choice /c YN /m "Run it unsigned anyway"
  if errorlevel 2 goto :end
  powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0Create-Shortcut.ps1"
)
:end
echo.
pause
