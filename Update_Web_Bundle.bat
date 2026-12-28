@echo off
title ENGAGE — Update GitHub Pages Bundle (docs\)
set "PY=C:\Users\WELCOME\AppData\Local\Programs\Python\Python312\python.exe"
if not exist "%PY%" set "PY=python"
echo Updating docs\ for GitHub Pages...
"%PY%" "%~dp0tools\build_pages_bundle.py"
echo.
echo Done! Open GitHub Desktop -> Commit -> Push origin to publish live.
pause
