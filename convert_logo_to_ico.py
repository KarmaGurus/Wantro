#!/usr/bin/env python3
"""
Convert logo.png to logo.ico for PyInstaller
"""
from PIL import Image
import os

def convert_png_to_ico():
    try:
        # Check if logo.png exists
        if not os.path.exists('logo.png'):
            print("❌ logo.png not found in current directory!")
            return False
        
        # Open the PNG image
        img = Image.open('logo.png')
        
        # Create multiple sizes for the ICO file (Windows standard)
        sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
        img_list = []
        
        for size in sizes:
            resized_img = img.resize(size, Image.Resampling.LANCZOS)
            img_list.append(resized_img)
        
        # Save as ICO
        img.save('logo.ico', format='ICO', sizes=sizes)
        print("✅ Successfully converted logo.png to logo.ico")
        print("✅ Now you can build your .exe with the proper icon!")
        return True
        
    except Exception as e:
        print(f"❌ Error converting logo: {e}")
        return False

if __name__ == "__main__":
    print("🔄 Converting logo.png to logo.ico...")
    convert_png_to_ico()
