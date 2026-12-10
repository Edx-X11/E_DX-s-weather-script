@echo off
rem Signs the E_DX Weather app as EDX_X11 (run once, and again after updates).
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0Sign-WindowsApp.ps1"
echo.
pause
