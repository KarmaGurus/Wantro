@echo off
echo Starting Wantro Bucket List Tracker...
echo.
echo Installing dependencies if needed...
pip install -r requirements.txt
echo.
echo Launching Wantro...
python main.py
if errorlevel 1 (
    echo.
    echo CustomTkinter failed, trying standard tkinter version...
    python main_tkinter.py
)
pause 