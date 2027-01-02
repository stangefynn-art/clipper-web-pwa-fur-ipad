@echo off
chcp 65001 >nul
title Ruediger eskaliert
cd /d "%~dp0"
set PYTHONUTF8=1
set UV_INSTALL_DIR=%~dp0.pc\uv
set UV_NO_MODIFY_PATH=1
set UV_PYTHON_INSTALL_DIR=%~dp0.pc\python
set UV_CACHE_DIR=%~dp0.pc\cache
if exist ".pc\fertig.txt" goto start
echo.
echo   Erster Start: Es werden etwa 1 GB geladen, das dauert ein paar Minuten.
echo   Alles landet im Ordner .pc in diesem Projekt.
echo.
if not exist ".pc\uv\uv.exe" powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://astral.sh/uv/install.ps1 | iex"
if not exist ".pc\uv\uv.exe" goto fehler
".pc\uv\uv.exe" venv --clear --python 3.13 ".pc\venv" || goto fehler
".pc\uv\uv.exe" pip install --python ".pc\venv\Scripts\python.exe" -r "pc\pakete.txt" || goto fehler
echo ok> ".pc\fertig.txt"
:start
set PATH=%~dp0.pc\bin;%PATH%
".pc\venv\Scripts\python.exe" "pc\einrichten.py"
echo.
pause
exit /b
:fehler
echo.
echo   Das hat nicht geklappt. Bitte ein Foto von diesem Fenster an Claude schicken.
pause
