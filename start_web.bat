@echo off
cd /d "%~dp0"
python -m pip install -r requirements-web.txt
if errorlevel 1 goto failed
python build_web.py --serve
if errorlevel 1 goto failed
exit /b 0
:failed
 echo Web-Build fehlgeschlagen. Bitte die Meldungen oben pruefen.
 pause
