# ARGOS Online: stösst die Online-Prüfung auf GitHub an (Windows-Aufgabe "ARGOS Online-Anstoss", alle 5 Min.).
# Nutzt die vorhandene GitHub-Anmeldung dieses PCs (gh). Hier steht kein Passwort und kein Token.
$log = Join-Path $PSScriptRoot "letzter-anstoss.txt"
$gh = (Get-Command gh -ErrorAction SilentlyContinue).Source
if (-not $gh) { $gh = "C:\Program Files\GitHub CLI\gh.exe" }
try {
  $out = & $gh workflow run online.yml -R VrilyaSSLuxion/ARGOS-Tracker 2>&1 | Out-String
  $ok = $LASTEXITCODE -eq 0
} catch { $out = "$_"; $ok = $false }
"$(Get-Date -Format 'dd.MM.yyyy HH:mm:ss')  $(if ($ok) {'OK'} else {'FEHLER'})  $($out.Trim())" | Out-File $log -Encoding utf8
if (-not $ok) { exit 1 }
