@echo off
rem Legt eine Verknuepfung in den Windows-Autostart, damit das Fruehwarnsystem
rem nach jedem Hochfahren automatisch im Hintergrund laeuft (ohne Browserfenster).
set "LNK=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\Fruehwarnsystem.lnk"
powershell -NoProfile -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut($env:LNK); $s.TargetPath=(Get-Command pyw -ErrorAction SilentlyContinue).Source; if(-not $s.TargetPath){$s.TargetPath=(Get-Command pythonw).Source}; $s.Arguments='\"%~dp0app\main.py\" --no-browser'; $s.WorkingDirectory='%~dp0'; $s.Save()"
if exist "%LNK%" (echo Autostart ist eingeschaltet.) else (echo Das hat nicht geklappt.)
pause
