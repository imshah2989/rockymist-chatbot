@echo off
echo ===================================================
echo Starting RockyMist Chatbot...
echo ===================================================

echo Starting Backend Server...
start "RockyMist Backend" cmd /k "cd backend && python -m uvicorn main:app --reload"

echo Starting Frontend Server...
start "RockyMist Frontend" cmd /k "cd frontend && npm run dev"

echo ===================================================
echo Services are starting in new windows.
echo Backend: http://127.0.0.1:8000
echo Frontend: http://localhost:5173
echo ===================================================
pause
