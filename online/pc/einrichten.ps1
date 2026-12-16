# Richtet die Windows-Aufgabe ein. Nochmal ausführen schadet nicht.
$ziel = Join-Path $env:LOCALAPPDATA "ARGOS-Online"
New-Item -ItemType Directory -Force $ziel | Out-Null
Copy-Item (Join-Path $PSScriptRoot "anstoss.ps1") $ziel -Force
$a = New-ScheduledTaskAction -Execute "$env:SystemRoot\System32\conhost.exe" -Argument "--headless powershell.exe -NoProfile -ExecutionPolicy Bypass -File `"$ziel\anstoss.ps1`""
$t = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 5)
$s = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 3)
$p = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName "ARGOS Online-Anstoss" -Action $a -Trigger $t -Settings $s -Principal $p -Description "Startet alle 5 Minuten die ARGOS-Online-Pruefung auf GitHub, solange der PC an ist." -Force | Out-Null
Write-Host "Eingerichtet: ARGOS Online-Anstoss (alle 5 Minuten)."
