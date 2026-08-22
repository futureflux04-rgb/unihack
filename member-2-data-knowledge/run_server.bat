@echo off
echo ===================================================
echo Starting Member 2 Knowledge Service...
echo Server:  http://127.0.0.1:8001
echo Swagger: http://127.0.0.1:8001/docs
echo Health:  http://127.0.0.1:8001/health
echo ===================================================
echo.

if exist .venv\Scripts\activate.bat (
    echo Activating virtual environment (.venv)...
    call .venv\Scripts\activate.bat
) else if exist venv\Scripts\activate.bat (
    echo Activating virtual environment (venv)...
    call venv\Scripts\activate.bat
) else if exist env\Scripts\activate.bat (
    echo Activating virtual environment (env)...
    call env\Scripts\activate.bat
) else (
    echo No virtual environment found. Using system Python...
)

echo Starting server...
python -m uvicorn knowledge_service.main:app --reload --host 127.0.0.1 --port 8001
pause
