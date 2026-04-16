@echo off
setlocal enabledelayedexpansion

echo 🛒 Real Mart — Starting up...

:: Try to find a working python (ignoring 3.14)
set PYTHON_EXE=
set PY_LAUNCHER=

where py >nul 2>&1
if !errorlevel! equ 0 (
    set PY_LAUNCHER=py
)

where python >nul 2>&1
if !errorlevel! equ 0 (
    for /f "tokens=*" %%i in ('where python') do (
        if NOT "%%i" == "C:\Python314\python.exe" (
            set PYTHON_EXE=%%i
            goto found
        )
    )
)

:found
if defined PY_LAUNCHER (
    echo [INFO] Using py launcher (-3.12)...
    py -3.12 main.py
) else if defined PYTHON_EXE (
    echo [INFO] Using system python: !PYTHON_EXE!
    "!PYTHON_EXE!" main.py
) else (
    echo [ERROR] No working Python found! 
    echo Please install Python 3.12 from python.org
    pause
    exit /b 1
)

pause
