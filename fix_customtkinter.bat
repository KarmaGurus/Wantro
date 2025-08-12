@echo off
echo Fixing CustomTkinter for Python 3.13...
echo.
echo Uninstalling old version...
pip uninstall customtkinter -y
echo.
echo Installing compatible version...
pip install customtkinter>=5.2.1
echo.
echo If that doesn't work, trying latest version...
pip install --upgrade customtkinter
echo.
echo Done! Try running the app again.
pause 