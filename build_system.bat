@echo off
setlocal

echo ========================================
echo Configuring CMake...
echo ========================================

cmake -S . -B build-vs -G "Visual Studio 18 2026"

if errorlevel 1 (
    echo ERROR: CMake configuration failed!
    exit /b 1
)

echo ========================================
echo Cleaning build...
echo ========================================

cmake --build build-vs --target clean --config Debug

if errorlevel 1 (
    echo ERROR: Clean failed!
    exit /b 2
)

echo ========================================
echo Rebuilding solution...
echo ========================================

cmake --build build-vs --config Debug --parallel

if errorlevel 1 (
    echo ERROR: Build failed!
    exit /b 3
)

echo ========================================
echo SUCCESS: Configuration and build passed!
echo ========================================

exit /b 0