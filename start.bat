@echo off
cd /d "%~dp0"
echo Starting FIOS API Gateway...
python -m uvicorn services.api_gateway.main:app --host 127.0.0.1 --port 8000 --reload
pause
