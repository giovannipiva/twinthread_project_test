@echo off
REM Auto-refresh Gemini files daily
REM Schedule this with Windows Task Scheduler

cd "C:\Users\sesa461947\AppData\Roaming\npm\twinthread_project_test with CLAUDE"

echo ========================================
echo Gemini Files Auto-Refresh
echo ========================================
echo.

python upload_to_gemini.py

echo.
echo ========================================
echo Refresh completed at %date% %time%
echo ========================================
pause
