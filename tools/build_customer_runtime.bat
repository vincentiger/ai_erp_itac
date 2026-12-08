@echo off
setlocal
cd /d "%~dp0.."
py -3.10 tools\build_customer_runtime.py --root "%CD%" --output "%CD%\customer-runtime.zip"
if errorlevel 1 (
  echo [ERROR] Customer runtime build failed.
  exit /b 1
)
echo [OK] Created customer-runtime.zip
endlocal
