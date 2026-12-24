@echo off
rem Startet NeedleCam. Beim ersten Mal werden die noetigen Pakete in den Ordner .venv geladen.
cd /d "%~dp0"
if exist .venv\fertig goto start
where py >nul 2>nul
if errorlevel 1 (
  echo Python is missing / Python fehlt: https://www.python.org/downloads/windows/
  pause
  exit /b 1
)
echo Setup, please wait / Einmalige Einrichtung, bitte warten ...
py -3 -m venv .venv || goto fehler
.venv\Scripts\python -m pip install -r requirements.txt || goto fehler
powershell -NoProfile -Command "$p=(Get-Location).Path; $s=(New-Object -ComObject WScript.Shell).CreateShortcut([Environment]::GetFolderPath('Desktop')+'\NeedleCam.lnk'); $s.TargetPath=$p+'\.venv\Scripts\pythonw.exe'; $s.Arguments='needlecam.py'; $s.WorkingDirectory=$p; $s.IconLocation=$p+'\icon.ico'; $s.Save()"
echo ok> .venv\fertig
:start
start "" .venv\Scripts\pythonw.exe needlecam.py
exit /b 0
:fehler
echo Setup failed / Einrichtung fehlgeschlagen.
pause
exit /b 1
