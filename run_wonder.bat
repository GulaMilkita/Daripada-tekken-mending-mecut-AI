@echo off
cd /d "%~dp0"
set PYTHONPATH=%~dp0
python -m uvicorn SOURCE.api:app --host 127.0.0.1 --port 8000
pause