# Wantro Setup Guide

## Prerequisites

### 1. Install Python
1. Download Python from [python.org](https://www.python.org/downloads/)
2. During installation, make sure to check "Add Python to PATH"
3. Verify installation by opening Command Prompt and typing: `python --version`

### 2. Install Dependencies
Open Command Prompt in the Wantro folder and run:
```bash
pip install -r requirements.txt
```

## Running the Application

### Option 1: Using the Batch File (Easiest)
Double-click `run_wantro.bat` in the Wantro folder.

### Option 2: Using Command Line
1. Open Command Prompt in the Wantro folder
2. Run: `python main.py`

## Creating an Executable

### Option 1: Using the Batch File
Double-click `build_exe.bat` in the Wantro folder.

### Option 2: Using Command Line
1. Install PyInstaller: `pip install pyinstaller`
2. Build executable: `pyinstaller --onefile --windowed --name Wantro main.py`
3. Find the executable in the `dist` folder

## Troubleshooting

### Python not found
- Make sure Python is installed and added to PATH
- Try using `py` instead of `python` on Windows

### CustomTkinter not found
- Run: `pip install customtkinter==5.2.0`

### Permission errors
- Run Command Prompt as Administrator

## Features Overview

✅ **Modern UI**: Apple-inspired design with pastel colors  
✅ **Input Fields**: Name, Description, Cost, Category  
✅ **Data Storage**: Automatic JSON file saving  
✅ **Sorting**: By name, cost (both directions), category  
✅ **Responsive**: Adapts to window resizing  
✅ **Error Handling**: Validates inputs and shows helpful messages  
✅ **Sample Data**: 3 example entries included  

## File Structure
```
Wantro/
├── main.py              # Main application
├── data.json            # Data storage (auto-created)
├── requirements.txt     # Dependencies
├── run_wantro.bat      # Easy run script
├── build_exe.bat       # Build executable script
├── README.md           # Main documentation
└── SETUP.md            # This setup guide
``` 