@echo off
echo Building Wantro.exe with logo...
echo.

REM --- Ensure PyInstaller is installed ---
python -m pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo Installing PyInstaller...
    python -m pip install pyinstaller
)

REM --- Check if logo.png exists ---
if not exist "logo.png" (
    echo ❌ logo.png not found in current directory!
    echo Please make sure logo.png is in the same folder as this script.
    pause
    exit /b 1
)

REM --- Convert logo.png to logo.ico ---
echo Converting logo.png to logo.ico...
python convert_logo_to_ico.py

REM --- Check if conversion was successful ---
if not exist "logo.ico" (
    echo ❌ Failed to create logo.ico! Cannot build .exe with icon.
    pause
    exit /b 1
)

REM --- Clean previous builds ---
if exist "dist" (
    echo Cleaning previous builds...
    rmdir /s /q "dist"
)
if exist "build" (
    echo Cleaning build folder...
    rmdir /s /q "build"
)
if exist "*.spec" (
    echo Cleaning spec files...
    del "*.spec"
)

REM --- Build the executable ---
echo Building executable with logo.ico...
python -m PyInstaller --onefile --windowed --icon=logo.ico --add-data "logo.png;." --add-data "logo.ico;." --name "Wantro" main.py

REM --- Check if build was successful ---
if exist "dist\Wantro.exe" (
    echo.
    echo ✅ Build successful! 
    echo ✅ Check the 'dist' folder for Wantro.exe
    echo ✅ Your logo should now appear as the application icon!
    echo.
    echo Opening dist folder...
    start "" "dist"
) else (
    echo.
    echo ❌ Build failed! Check the error messages above.
    echo.
)

pause
