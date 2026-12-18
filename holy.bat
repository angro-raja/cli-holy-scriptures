@echo off
setlocal
set "PY=%~dp0holy.py"

where py >nul 2>&1 && (py -3 "%PY%" %* & exit /b %errorlevel%)
where python >nul 2>&1 && (python "%PY%" %* & exit /b %errorlevel%)
echo Python 3 not found in PATH.
exit /b 1