@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  python -m venv .venv || py -3 -m venv .venv || goto fail
)
.venv\Scripts\python.exe -m pip install -r requirements.txt || goto fail
.venv\Scripts\python.exe deployment\seed_dev.py || goto fail
start "Quizora timeout worker" .venv\Scripts\python.exe deployment\timeout_worker.py
 echo Open http://127.0.0.1:5001
.venv\Scripts\python.exe app.py
if errorlevel 1 goto fail
exit /b 0
:fail
echo Setup failed. Check Python installation and internet connection.
pause
exit /b 1
