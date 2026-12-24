@echo off
setlocal EnableExtensions
rem Use the same Python interpreter for compilation and execution.
rem Usage: run_python_tests.bat [generated-folder]
set "ROOT=%~1"
if not defined ROOT set "ROOT=%~dp0generated"
py -3 "%~dp0converter\run_python_tests.py" "%ROOT%"
exit /b %errorlevel%
