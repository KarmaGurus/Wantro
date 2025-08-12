@echo off
echo Building Wantro Executable...
echo.
echo Installing PyInstaller if needed...
pip install pyinstaller
echo.
echo Creating executable...
pyinstaller --onefile --windowed --name Wantro --icon=NONE main.py
echo.
echo Executable created in dist folder!
echo You can find Wantro.exe in the dist directory.
pause 