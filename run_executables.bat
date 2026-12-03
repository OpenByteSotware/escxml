@echo off
setlocal EnableExtensions DisableDelayedExpansion

rem Usage: run_executables.bat relative\subfolder

if "%~1"=="" (
    echo Usage: %~nx0 relative\subfolder 1>&2
    exit /b 2
)

rem Resolve the supplied folder relative to this batch file.
for %%I in ("%~dp0%~1") do set "SEARCH_ROOT=%%~fI"

if not exist "%SEARCH_ROOT%\" (
    echo ERROR: Search folder does not exist: "%SEARCH_ROOT%" 1>&2
    exit /b 2
)

set /a EXECUTED=0
set /a FAILURES=0

for /r "%SEARCH_ROOT%" %%F in (*.exe) do call :RunOne "%%~fF"

echo Total files executed: %EXECUTED%
echo Total failures: %FAILURES%

if not "%FAILURES%"=="0" exit /b 1
exit /b 0

:RunOne
set /a EXECUTED+=1
echo Running: "%~1"
"%~1"
set "RUN_EXIT_CODE=%ERRORLEVEL%"
if not "%RUN_EXIT_CODE%"=="0" (
    echo FAILURE: "%~1" returned exit code %RUN_EXIT_CODE%
    set /a FAILURES+=1
)
exit /b 0
