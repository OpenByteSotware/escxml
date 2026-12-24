@echo off
setlocal EnableExtensions EnableDelayedExpansion
rem Run every generated ESCXML Python bytecode entry point.
rem Usage: run_python_tests.bat [generated-folder]
set "ROOT=%~1"
if not defined ROOT set "ROOT=%~dp0generated"
if not exist "%ROOT%" (
    echo Missing generated folder: "%ROOT%"
    exit /b 2
)
set /a TOTAL=0
set /a FAIL=0
for /r "%ROOT%" %%F in (main.pyc) do (
    set /a TOTAL+=1
    echo Running: "%%~fF"
    py -3 "%%~fF"
    if errorlevel 1 (
        echo FAILURE: "%%~fF" returned nonzero exit code
        set /a FAIL+=1
    )
)
echo Total Python files executed: !TOTAL!
echo Total failures: !FAIL!
if !TOTAL! EQU 0 exit /b 2
if !FAIL! GTR 0 exit /b 1
exit /b 0
