@echo off
title ENGAGE — THE YOUNGAGE | Robotics Studio
set "PY=C:\Users\WELCOME\AppData\Local\Programs\Python\Python312\python.exe"
if not exist "%PY%" set "PY=python"
echo Starting ENGAGE Robotics Manual Studio at http://127.0.0.1:8765/dashboard.html
echo Keep this window open while using the Studio. Press Ctrl+C to stop.
"%PY%" "%~dp0tools\studio_server.py" 8765
pause
