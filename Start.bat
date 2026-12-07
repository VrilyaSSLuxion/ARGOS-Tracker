@echo off
rem Frühwarnsystem starten (Doppelklick). Öffnet die Oberfläche im Browser.
cd /d "%~dp0"
where pyw >nul 2>nul && (start "" pyw "%~dp0app\main.py" & exit /b)
where pythonw >nul 2>nul && (start "" pythonw "%~dp0app\main.py" & exit /b)
echo Python wurde nicht gefunden.
echo Bitte Python von https://www.python.org/downloads/ installieren
echo und beim Installieren das Haekchen "Add python.exe to PATH" setzen.
start "" https://www.python.org/downloads/
pause
