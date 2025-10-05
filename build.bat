@echo off
echo Building CFB ScoreBug executable...

REM Get the current directory
set SCRIPT_DIR=%~dp0
echo Working directory: %SCRIPT_DIR%

REM Change to script directory
cd /d "%SCRIPT_DIR%"

REM Check if main.py exists
if not exist main.py (
    echo ERROR: main.py not found in current directory!
    echo Current directory: %CD%
    dir *.py
    pause
    exit /b 1
)

echo Found main.py, proceeding with build...

REM Check if pyinstaller is installed
pyinstaller --version >nul 2>&1
if errorlevel 1 (
    echo PyInstaller not found. Installing...
    pip install pyinstaller
    if errorlevel 1 (
        echo Failed to install PyInstaller. Try running: pip install pyinstaller
        pause
        exit /b 1
    )
)

REM Clean previous builds
echo Cleaning previous builds...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist *.spec del *.spec

REM Show current Python and pip info
echo Python version:
python --version
echo.
echo Current directory contents:
dir *.py

REM Try different PyInstaller approaches with full path
echo.
echo Attempting build method 1 (standard onefile)...
pyinstaller --onefile --windowed --name "CFB_ScoreBug" --clean "%SCRIPT_DIR%main.py"

if not exist dist\CFB_ScoreBug.exe (
    echo Method 1 failed. Trying method 2 (no onefile)...
    pyinstaller --windowed --name "CFB_ScoreBug" --clean "%SCRIPT_DIR%main.py"
)

if not exist dist\CFB_ScoreBug.exe (
    echo Method 2 failed. Trying method 3 (console mode)...
    pyinstaller --onefile --name "CFB_ScoreBug" --clean "%SCRIPT_DIR%main.py"
)

if not exist dist\CFB_ScoreBug.exe (
    echo Method 3 failed. Trying method 4 (basic build)...
    pyinstaller main.py --name "CFB_ScoreBug"
)

if not exist dist\CFB_ScoreBug.exe (
    echo All standard methods failed. Trying to reinstall PyInstaller...
    pip uninstall pyinstaller -y
    pip install pyinstaller==5.13.2
    if not errorlevel 1 (
        pyinstaller --onefile --windowed --name "CFB_ScoreBug" --clean main.py
    )
)

echo.
if exist dist\CFB_ScoreBug.exe (
    echo ========================================
    echo BUILD SUCCESSFUL!
    echo ========================================
    echo Executable created at: %CD%\dist\CFB_ScoreBug.exe
    echo File size: 
    for %%A in (dist\CFB_ScoreBug.exe) do echo %%~zA bytes
    echo.
    echo You can now run the application by double-clicking CFB_ScoreBug.exe
    echo ========================================
) else (
    echo ========================================
    echo BUILD FAILED
    echo ========================================
    echo All build methods failed. 
    echo.
    echo ALTERNATIVES:
    echo 1. Run directly: python main.py
    echo 2. Use run.bat for easier execution
    echo 3. Check if all dependencies are installed
    echo.
    echo If the error persists, try:
    echo   pip install --upgrade pyinstaller
    echo   pip install --upgrade setuptools
    echo ========================================
)
echo.
pause