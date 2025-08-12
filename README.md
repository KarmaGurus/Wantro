# Wantro - Bucket List Tracker

A modern, colorful bucket list tracker built with CustomTkinter featuring a beautiful Apple-inspired UI.

## Features

- **Password Protection**: SHA256-hashed password authentication
- **Modern UI**: Clean, pastel-colored interface with rounded buttons and smooth hover effects
- **Item Management**: Add, view, and delete bucket list items
- **Categories**: Organize items by Short Term, Long Term, or Recurring goals
- **Sorting**: Sort items by name, cost (low-high/high-low), or category
- **Data Persistence**: Automatically saves data to JSON file
- **Responsive Design**: Adapts to window resizing

## Installation

1. Install Python 3.7 or higher
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Troubleshooting Python 3.13 Issues

If you're using Python 3.13 and get a `distutils` error:
1. Run `fix_customtkinter.bat` to install a compatible version
2. Or use the standard tkinter version: `python main_tkinter.py`

## Usage

Run the application:
```bash
python main.py
```

### Adding Items
1. Fill in the Item Name (required)
2. Add a Description (required)
3. Enter Expected Cost (optional, defaults to $0.00)
4. Select a Category from the dropdown
5. Click "Add Item" to save

### Sorting
Use the sort buttons to organize your list by:
- Name (alphabetical)
- Cost (low to high or high to low)
- Category

### Data Storage
All data is automatically saved to `data.json` in the same directory as the application.

## File Structure

- `main.py` - Main application code
- `data.json` - Data storage file (created automatically)
- `config.json` - Password configuration file (created automatically)
- `requirements.txt` - Python dependencies
- `README.md` - This file

## Sample Data

The app comes with 3 sample entries to get you started:
- Visit Japan (Long Term)
- Learn to Play Guitar (Short Term)  
- Monthly Charity Donation (Recurring)

## Creating an Executable

To create a standalone .exe file:

1. Install PyInstaller:
   ```bash
   pip install pyinstaller
   ```

2. Create the executable:
   ```bash
   pyinstaller --onefile --windowed --name Wantro main.py
   ```

The executable will be created in the `dist` folder.
