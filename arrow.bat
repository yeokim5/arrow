@echo off
echo Starting Natural Key Navigator...

REM Try to find Python in common locations
set PYTHON_CMD=

REM Check if python is in PATH
python --version >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    set PYTHON_CMD=python
    goto :run_script
)

REM Check if py launcher is available (Windows Python Launcher)
py --version >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    set PYTHON_CMD=py
    goto :run_script
)

REM Check common Python installation paths
for %%P in (
    "C:\Python312\python.exe"
    "C:\Python311\python.exe"
    "C:\Python310\python.exe"
    "C:\Python39\python.exe"
    "C:\Python38\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python310\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python39\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python38\python.exe"
    "%PROGRAMFILES%\Python312\python.exe"
    "%PROGRAMFILES%\Python311\python.exe"
    "%PROGRAMFILES%\Python310\python.exe"
    "%PROGRAMFILES%\Python39\python.exe"
    "%PROGRAMFILES%\Python38\python.exe"
) do (
    if exist %%P (
        set PYTHON_CMD=%%P
        goto :run_script
    )
)

REM If no Python found, show error
echo Error: Python not found!
echo Please install Python from https://python.org or add it to your PATH
echo.
echo Searched locations:
echo - python command in PATH
echo - py launcher
echo - Common installation directories
pause
exit /b 1

:run_script
echo Using Python: %PYTHON_CMD%
%PYTHON_CMD% arrow.py
if %ERRORLEVEL% NEQ 0 (
    echo Error: Failed to run the script.
    echo Please check if arrow.py exists in the current directory.
    pause
    exit /b %ERRORLEVEL%
)

echo Script completed successfully.
pause 