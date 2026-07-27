# Run from project root: c:\Users\Suleiman\Desktop\ai-agent-1

Write-Host "=== FIOS Setup ===" -ForegroundColor Cyan

if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
    Write-Host "Created .env from .env.example - add your API keys if not already set." -ForegroundColor Yellow
}

Write-Host "Installing dependencies..." -ForegroundColor Cyan
python -m pip install -r requirements.txt

Write-Host "Running tests..." -ForegroundColor Cyan
python -m pytest tests/ -v --tb=short
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host ""
Write-Host "Starting API server at http://127.0.0.1:8000" -ForegroundColor Green
Write-Host "  Dashboard: http://127.0.0.1:8000/dashboard" -ForegroundColor Green
Write-Host "  API docs:  http://127.0.0.1:8000/docs" -ForegroundColor Green
Write-Host ""

python -m uvicorn services.api_gateway.main:app --host 127.0.0.1 --port 8000 --reload
