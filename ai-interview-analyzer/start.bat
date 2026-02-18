@echo off
echo Starting AI Interview Readiness Analyzer...
echo ========================================

echo Building and starting Docker containers...
docker-compose up --build

echo.
echo Application started!
echo Frontend: http://localhost:3000
echo Backend API: http://localhost:8000
echo API Docs: http://localhost:8000/docs