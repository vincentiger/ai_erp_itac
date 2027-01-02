@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" -m central_api.app
) else (
  py -3.10 -m central_api.app
)
