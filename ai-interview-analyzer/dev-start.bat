@echo off
echo Starting AI Interview Analyzer in Development Mode...
echo ====================================================

echo Starting backend server...
start cmd /k "cd backend && uvicorn app.main:app --reload --port 8000"

timeout /t 5

echo Starting frontend server...
start cmd /k "cd frontend && npm start"

echo.
echo Development servers started!
echo Frontend: http://localhost:3000
echo Backend API: http://localhost:8000
echo API Docs: http://localhost:8000/docs