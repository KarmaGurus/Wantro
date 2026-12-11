import customtkinter as ctk
import json
import os
import hashlib
import csv
import random
import sys
from tkinter import messagebox, filedialog
from typing import List, Dict, Any
from PIL import Image

# Set appearance mode and color theme - DARK MODE ONLY
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

def get_resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller"""
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        # For development, try multiple possible paths
        possible_paths = [
            os.path.abspath("."),  # Current directory
            os.path.dirname(os.path.abspath(__file__)),  # Directory of this script
            os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."),  # Parent directory
        ]
        
        for path in possible_paths:
            full_path = os.path.join(path, relative_path)
            if os.path.exists(full_path):
                return full_path
        
        # If none found, return the current directory path
        return os.path.join(os.path.abspath("."), relative_path)
    
    return os.path.join(base_path, relative_path)

class PasswordManager:
    def __init__(self):
        self.config_file = os.path.join(os.path.expanduser("~"), "wantro_config.json")
        
    def hash_password(self, password: str) -> str:
        return hashlib.sha256(password.encode()).hexdigest()
        
    def load_config(self) -> Dict[str, Any]:
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                return {}
        return {}
        
    def save_config(self, config: Dict[str, Any]):
        try:
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)
        except Exception as e:
            print(f"Error saving config: {e}")
            
    def is_password_set(self) -> bool:
        config = self.load_config()
        return 'password_hash' in config
        
    def verify_password(self, password: str) -> bool:
        config = self.load_config()
        stored_hash = config.get('password_hash', '')
        return self.hash_password(password) == stored_hash
        
    def set_password(self, password: str):
        config = self.load_config()
        config['password_hash'] = self.hash_password(password)
        self.save_config(config)
        
    def get_name(self) -> str:
        config = self.load_config()
        return config.get('name', '').strip()
    
    def set_name(self, name: str):
        config = self.load_config()
        config['name'] = name.strip()
        self.save_config(config)
    
    def get_age(self) -> int:
        config = self.load_config()
        age = config.get('age')
        try:
            return int(age) if age is not None else 0
        except Exception:
            return 0
    
    def set_age(self, age: int):
        config = self.load_config()
        config['age'] = int(age)
        self.save_config(config)
        
    def get_currency(self) -> str:
        config = self.load_config()
        return config.get('currency', '$')
        
    def set_currency(self, currency: str):
        config = self.load_config()
        config['currency'] = currency
        self.save_config(config)
        
    def delete_all_data(self):
        files_to_delete = [
            os.path.join(os.path.expanduser("~"), "wantro_data.json"),
            os.path.join(os.path.expanduser("~"), "wantro_config.json")
        ]
        for file in files_to_delete:
            if os.path.exists(file):
                os.remove(file)

class PasswordDialog:
    def __init__(self, parent, is_setup=False, initial_name="", verifier=None):
        self.dialog = ctk.CTkToplevel(parent)
        self.dialog.title("Wantro - Login" if not is_setup else "Wantro - Setup")
        self.dialog.geometry("480x400" if not is_setup else "480x580")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.palette = getattr(parent, 'palette', {
            "bg_main": "#2C2C2E",
            "bg_secondary": "#1C1C1E",
            "bg_tertiary": "#2C2C2E",
            "text_primary": "#FFFFFF",
            "text_secondary": "#9E9EA1",
            "accent": "#BF5AF2",
            "border": "#38383A",
            "accent_hover": "#A94AE2",
            "accent_text": "#FFFFFF",
            "gray": "#8E8E93",
            "hover": "#2A2A2C"
        })
        
        self.dialog.update_idletasks()
        width = self.dialog.winfo_width()
        height = self.dialog.winfo_height()
        x = (self.dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (height // 2)
        self.dialog.geometry(f"{width}x{height}+{x}+{y}")
        
        self.is_setup = is_setup
        self.initial_name = initial_name
        self.verifier = verifier
        self.result = None
        
        self.create_widgets()
        
        self.dialog.bind('<Return>', lambda e: self.submit())
    
    def create_widgets(self):
        main_frame = ctk.CTkFrame(self.dialog, fg_color=self.palette["bg_tertiary"])
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        header_frame = ctk.CTkFrame(main_frame, fg_color=self.palette["bg_secondary"], corner_radius=15)
        header_frame.pack(fill="x", pady=(0, 20))
        
        # Load and display logo
        try:
            logo_path = get_resource_path("logo.png")
            print(f"Trying to load logo from: {logo_path}")
            if os.path.exists(logo_path):
                print(f"Logo found at: {logo_path}")
                logo_image = Image.open(logo_path)
                logo_image = logo_image.resize((64, 64), Image.Resampling.LANCZOS)
                
                # Use CTkImage instead of PIL ImageTk for better compatibility
                logo_ctk_image = ctk.CTkImage(light_image=logo_image, dark_image=logo_image, size=(64, 64))
                
                logo_label = ctk.CTkLabel(
                    header_frame,
                    image=logo_ctk_image,
                    text=""
                )
                logo_label.pack(pady=(20, 10))
            else:
                print(f"Logo not found at: {logo_path}")
                # Fallback to emoji if logo not found
                logo_label = ctk.CTkLabel(
                    header_frame,
                    text="🎯",
                    font=ctk.CTkFont(size=64),
                    text_color=self.palette["accent"]
                )
                logo_label.pack(pady=(20, 10))
        except Exception as e:
            print(f"Error loading logo: {e}")
            # Fallback to emoji if logo loading fails
            logo_label = ctk.CTkLabel(
                header_frame,
                text="🎯",
                font=ctk.CTkFont(size=64),
                text_color=self.palette["accent"]
            )
            logo_label.pack(pady=(20, 10))
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="Wantro",
            font=ctk.CTkFont(size=32, weight="bold"),
            text_color=self.palette["accent"]
        )
        title_label.pack(pady=(0, 5))
        
        if self.is_setup:
            subtitle_label = ctk.CTkLabel(
                header_frame,
                text="Create Your Profile",
                font=ctk.CTkFont(size=16),
                text_color=self.palette["text_secondary"]
            )
            subtitle_label.pack(pady=(0, 20))
        else:
            greetings = [
                f"Welcome back, {self.initial_name}!",
                f"Good to see you, {self.initial_name}!",
                f"Hello again, {self.initial_name}!",
                f"Nice to have you back, {self.initial_name}!",
                f"Welcome, {self.initial_name}! Ready to continue?"
            ]
            greeting = random.choice(greetings)
            self.greeting_label = ctk.CTkLabel(
                header_frame,
                text=greeting,
                font=ctk.CTkFont(size=16),
                text_color=self.palette["text_secondary"],
                wraplength=400
            )
            self.greeting_label.pack(pady=(0, 20))
        
        form_frame = ctk.CTkFrame(main_frame, fg_color=self.palette["bg_tertiary"], corner_radius=15)
        form_frame.pack(fill="both", expand=True)
        
        content_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        if self.is_setup:
            name_label = ctk.CTkLabel(content_frame, text="Name:", font=ctk.CTkFont(size=14, weight="bold"), text_color=self.palette["text_primary"])
            name_label.pack(anchor="w", pady=(0, 5))
            
            self.name_entry = ctk.CTkEntry(
                content_frame,
                placeholder_text="Enter your name...",
                height=40,
                font=ctk.CTkFont(size=14),
                fg_color=self.palette["bg_tertiary"],
                border_color=self.palette["border"],
                text_color=self.palette["text_primary"]
            )
            self.name_entry.pack(fill="x", pady=(0, 15))
            
            age_label = ctk.CTkLabel(content_frame, text="Age:", font=ctk.CTkFont(size=14, weight="bold"), text_color=self.palette["text_primary"])
            age_label.pack(anchor="w", pady=(0, 5))
            
            age_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
            age_frame.pack(fill="x", pady=(0, 15))
            
            self.age_var = ctk.IntVar(value=25)
            self.age_slider = ctk.CTkSlider(
                age_frame,
                from_=13,
                to=100,
                number_of_steps=87,
                variable=self.age_var,
                command=self.update_age_label
            )
            self.age_slider.pack(side="left", fill="x", expand=True, padx=(0, 10))
            
            self.age_value_label = ctk.CTkLabel(
                age_frame,
                text="25",
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color=self.palette["accent"]
            )
            self.age_value_label.pack(side="right")
        
        password_label = ctk.CTkLabel(content_frame, text="Password:", font=ctk.CTkFont(size=14, weight="bold"), text_color=self.palette["text_primary"])
        password_label.pack(anchor="w", pady=(0, 5))
        
        self.password_entry = ctk.CTkEntry(
            content_frame,
            placeholder_text="Enter password...",
            show="*",
            height=40,
            font=ctk.CTkFont(size=14),
            fg_color=self.palette["bg_tertiary"],
            border_color=self.palette["border"],
            text_color=self.palette["text_primary"]
        )
        self.password_entry.pack(fill="x", pady=(0, 15))
        
        if self.is_setup:
            confirm_label = ctk.CTkLabel(content_frame, text="Confirm Password:", font=ctk.CTkFont(size=14, weight="bold"), text_color=self.palette["text_primary"])
            confirm_label.pack(anchor="w", pady=(0, 5))
            
            self.confirm_entry = ctk.CTkEntry(
                content_frame,
                placeholder_text="Confirm password...",
                show="*",
                height=40,
                font=ctk.CTkFont(size=14),
                fg_color=self.palette["bg_tertiary"],
                border_color=self.palette["border"],
                text_color=self.palette["text_primary"]
            )
            self.confirm_entry.pack(fill="x", pady=(0, 20))
        
        button_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        button_frame.pack(fill="x", pady=(0, 10))
        
        submit_text = "Create Profile" if self.is_setup else "Login"
        self.submit_button = ctk.CTkButton(
            button_frame,
            text=submit_text,
            command=self.submit,
            height=40,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=self.palette["accent"],
            hover_color=self.palette["accent_hover"],
            text_color=self.palette["accent_text"],
            corner_radius=8
        )
        self.submit_button.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        self.cancel_button = ctk.CTkButton(
            button_frame,
            text="Cancel",
            command=self.cancel,
            height=40,
            font=ctk.CTkFont(size=14),
            fg_color=self.palette["gray"],
            hover_color=self.palette["hover"],
            text_color=self.palette["accent_text"],
            corner_radius=8
        )
        self.cancel_button.pack(side="right", fill="x", expand=True, padx=(10, 0))
        
        self.password_entry.bind("<Return>", lambda e: self.submit_button.invoke())
        if self.is_setup:
            self.confirm_entry.bind("<Return>", lambda e: self.submit_button.invoke())
        
        if not self.is_setup and self.initial_name:
            greetings = [
                "{Name}, let's get delulu with this bucket list.",
                "{Name}, I wanna touch grass… in Switzerland.",
                "{Name}, what's the refund policy on life choices?",
                "Add \"accidentally move to Portugal\" to the list, {Name}.",
                "{Name}, how illegal is quitting everything to open a surf shack?",
                "Put \"live laugh disappear\" on the list, {Name}.",
                "{Name}, how do I become mysterious in a foreign country?",
                "{Name}, I'm one iced coffee away from booking a one-way flight.",
            ]
            choice = random.choice(greetings).replace("{Name}", self.initial_name)
            self.greeting_label.configure(text=choice)
    
    def update_age_label(self, value):
        self.age_value_label.configure(text=str(int(float(value))))
    
    def submit(self):
        if self.is_setup:
            self.setup_password()
        else:
            self.verify_password()
    
    def setup_password(self):
        password = self.password_entry.get().strip()
        confirm = self.confirm_entry.get().strip()
        name = getattr(self, 'name_entry', None).get().strip() if self.is_setup else ""
        age = getattr(self, 'age_var', None).get() if self.is_setup else 0
        
        if self.is_setup:
            if not name:
                messagebox.showerror("Error", "Please enter your name.")
                return
            if not (10 <= int(age) <= 100):
                messagebox.showerror("Error", "Please set a valid age (10–100).")
                return
        
        if not password:
            messagebox.showerror("Error", "Please enter a password.")
            return
        if len(password) < 4:
            messagebox.showerror("Error", "Password must be at least 4 characters long.")
            return
        if password != confirm:
            messagebox.showerror("Error", "Passwords do not match.")
            return
        
        self.result = {"password": password, "name": name, "age": int(age)} if self.is_setup else password
        self.dialog.destroy()
        
    def verify_password(self):
        password = self.password_entry.get().strip()
        if not password:
            messagebox.showerror("Error", "Please enter a password.")
            return
        if self.verifier is not None and not self.verifier(password):
            messagebox.showerror("Error", "Incorrect password.")
            return
        self.result = password
        self.dialog.destroy()
        
    def cancel(self):
        self.result = None
        self.dialog.destroy()
        
    def show(self):
        self.dialog.wait_window()
        return self.result

class SettingsPanel:
    def __init__(self, parent, password_manager, on_close):
        self.parent = parent
        self.password_manager = password_manager
        self.on_close = on_close
        self.result = None
        
        self.palette = getattr(parent, 'palette', {
            "bg_main": "#2C2C2E",
            "bg_secondary": "#1C1C1E",
            "bg_tertiary": "#2C2C2E",
            "text_primary": "#FFFFFF",
            "text_secondary": "#9E9EA1",
            "accent": "#BF5AF2",
            "error_bg": "#2A1515",
            "error": "#FF453A",
            "danger_hover": "#E53E3E",
            "accent_hover": "#A94AE2",
            "hover": "#2A2A2C",
            "border": "#38383A",
            "accent_text": "#FFFFFF",
            "gray": "#8E8E93"
        })
        
        self.settings_frame = ctk.CTkFrame(parent, fg_color=self.palette["bg_tertiary"], corner_radius=15)
        
        settings_container = ctk.CTkScrollableFrame(self.settings_frame, fg_color="transparent")
        settings_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        header_frame = ctk.CTkFrame(settings_container, fg_color=self.palette["bg_secondary"], corner_radius=15)
        header_frame.pack(fill="x", pady=(0, 20))
        
        # Load and display logo
        try:
            logo_path = get_resource_path("logo.png")
            if os.path.exists(logo_path):
                logo_image = Image.open(logo_path)
                logo_image = logo_image.resize((48, 48), Image.Resampling.LANCZOS)
                
                # Use CTkImage instead of PIL ImageTk for better compatibility
                logo_ctk_image = ctk.CTkImage(light_image=logo_image, dark_image=logo_image, size=(48, 48))
                
                logo_label = ctk.CTkLabel(
                    header_frame,
                    image=logo_ctk_image,
                    text=""
                )
                logo_label.pack(pady=(15, 5))
            else:
                # Fallback to emoji if logo not found
                logo_label = ctk.CTkLabel(
                    header_frame,
                    text="🎯",
                    font=ctk.CTkFont(size=48),
                    text_color=self.palette["accent"]
                )
                logo_label.pack(pady=(15, 5))
        except Exception as e:
            # Fallback to emoji if logo loading fails
            logo_label = ctk.CTkLabel(
                header_frame,
                text="🎯",
                font=ctk.CTkFont(size=48),
                text_color=self.palette["accent"]
            )
            logo_label.pack(pady=(15, 5))
        
        title_label = ctk.CTkLabel(
            header_frame, 
            text="Settings", 
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=self.palette["accent"]
        )
        title_label.pack(pady=(0, 15))
        
        content_frame = ctk.CTkFrame(settings_container, fg_color="transparent")
        content_frame.pack(fill="both", expand=True)
        
        currency_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        currency_frame.pack(fill="x", padx=20, pady=20)
        
        currency_label = ctk.CTkLabel(
            currency_frame,
            text="Currency Symbol:",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=self.palette["text_primary"]
        )
        currency_label.pack(anchor="w", pady=(0, 10))
        
        currency_select_frame = ctk.CTkFrame(currency_frame, fg_color="transparent")
        currency_select_frame.pack(fill="x", pady=(0, 15))
        
        self.currency_var = ctk.StringVar(value=self.password_manager.get_currency())
        
        current_currency_frame = ctk.CTkFrame(currency_select_frame, fg_color=self.palette["bg_secondary"], corner_radius=15)
        current_currency_frame.pack(fill="x", pady=(0, 15))
        
        current_label = ctk.CTkLabel(
            current_currency_frame,
            text="Current Currency:",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=self.palette["text_secondary"]
        )
        current_label.pack(side="left", padx=20, pady=15)
        
        self.current_currency_label = ctk.CTkLabel(
            current_currency_frame,
            text=self.currency_var.get(),
            font=ctk.CTkFont(size=32, weight="bold"),
            text_color=self.palette["accent"]
        )
        self.current_currency_label.pack(side="right", padx=20, pady=15)
        
        selector_frame = ctk.CTkFrame(currency_select_frame, fg_color=self.palette["bg_tertiary"], corner_radius=12, border_width=2, border_color=self.palette["border"])
        selector_frame.pack(fill="x", pady=(0, 15))
        
        selector_label = ctk.CTkLabel(
            selector_frame,
            text="Select New Currency:",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=self.palette["text_primary"]
        )
        selector_label.pack(anchor="w", padx=20, pady=(15, 10))
        
        currency_grid = ctk.CTkFrame(selector_frame, fg_color="transparent")
        currency_grid.pack(fill="x", padx=20, pady=(0, 15))
        
        self.currency_buttons = {}
        currency_options = ["$", "€", "₹", "£", "¥", "₽", "₩", "₪"]
        currency_names = ["USD", "EUR", "INR", "GBP", "JPY", "RUB", "KRW", "ILS"]
        
        for i, (symbol, name) in enumerate(zip(currency_options, currency_names)):
            row = i // 4
            col = i % 4
            currency_btn = ctk.CTkButton(
                currency_grid,
                text=f"{symbol}\n{name}",
                command=self.create_currency_command(symbol),
                width=80,
                height=60,
                font=ctk.CTkFont(size=16, weight="bold"),
                fg_color=self.palette["bg_secondary"] if symbol != self.currency_var.get() else self.palette["accent"],
                hover_color=self.palette["hover"] if symbol != self.currency_var.get() else self.palette["accent_hover"],
                text_color=self.palette["text_primary"] if symbol != self.currency_var.get() else self.palette["accent_text"],
                corner_radius=10,
                border_width=2 if symbol == self.currency_var.get() else 0
            )
            currency_btn.grid(row=row, column=col, padx=5, pady=5, sticky="ew")
            self.currency_buttons[symbol] = currency_btn
            currency_grid.grid_columnconfigure(col, weight=1)
        
        danger_frame = ctk.CTkFrame(content_frame, fg_color=self.palette["error_bg"], corner_radius=10)
        danger_frame.pack(fill="x", padx=20, pady=20)
        
        danger_label = ctk.CTkLabel(
            danger_frame,
            text="⚠️ Danger Zone",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=self.palette["error"]
        )
        danger_label.pack(pady=(15, 10))
        
        danger_desc = ctk.CTkLabel(
            danger_frame,
            text="This will permanently delete all your data and reset the app.",
            font=ctk.CTkFont(size=12),
            text_color=self.palette["text_secondary"]
        )
        danger_desc.pack(pady=(0, 15))
        
        delete_btn = ctk.CTkButton(
            danger_frame,
            text="🗑️ Delete All Data",
            command=self.delete_all_data,
            height=40,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=self.palette["error"],
            hover_color=self.palette["danger_hover"],
            text_color=self.palette["accent_text"],
            corner_radius=8
        )
        delete_btn.pack(pady=(0, 15))
        
        close_btn = ctk.CTkButton(
            content_frame,
            text="Close Settings",
            command=self.close_settings,
            height=40,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=self.palette["accent"],
            hover_color=self.palette["accent_hover"],
            text_color=self.palette["accent_text"],
            corner_radius=8
        )
        close_btn.pack(pady=20)
        
    def create_currency_command(self, symbol):
        return lambda: self.select_currency(symbol)
        
    def select_currency(self, symbol):
        self.currency_var.set(symbol)
        self.current_currency_label.configure(text=symbol)
        self.on_currency_change(symbol)
        
    def on_currency_change(self, value):
        self.password_manager.set_currency(value)
        if hasattr(self, 'current_currency_label'):
            self.current_currency_label.configure(text=value)
        for s, btn in self.currency_buttons.items():
            is_selected = (s == value)
            btn.configure(
                fg_color=self.palette["accent"] if is_selected else self.palette["bg_secondary"],
                hover_color=self.palette["accent_hover"] if is_selected else self.palette["hover"],
                text_color=self.palette["accent_text"] if is_selected else self.palette["text_primary"],
                border_width=2 if is_selected else 0
            )
        if hasattr(self.parent, 'update_summary'):
            self.parent.update_summary()
        if hasattr(self.parent, 'update_display'):
            self.parent.update_display()
        if hasattr(self.parent, 'update_cost_label'):
            self.parent.update_cost_label()
        
    def refresh_all_displays(self):
        self.on_currency_change(self.currency_var.get())
        messagebox.showinfo("Currency Updated", "All currency displays have been updated.")
        
    def delete_all_data(self):
        if messagebox.askyesno("Confirm Deletion", 
                              "Are you sure you want to delete ALL data?\n\nThis will:\n• Delete all bucket list items\n• Reset password\n• Reset settings\n\nThis action cannot be undone!"):
            self.password_manager.delete_all_data()
            messagebox.showinfo("Data Deleted", "All data has been deleted. The app will now close.")
            self.result = "delete"
            self.close_settings()
            
    def close_settings(self):
        if self.result == "delete":
            self.on_close("delete")
        else:
            self.on_close("close")
            
    def show(self):
        self.settings_frame.pack(fill="both", expand=True, pady=(0, 20))
        
    def hide(self):
        self.settings_frame.pack_forget()

class ProfilePanel:
    def __init__(self, parent, password_manager, on_close):
        self.parent = parent
        self.password_manager = password_manager
        self.on_close = on_close
        
        self.palette = getattr(parent, 'palette', {
            "bg_main": "#2C2C2E",
            "bg_secondary": "#1C1C1E",
            "bg_tertiary": "#2C2C2E",
            "text_primary": "#FFFFFF",
            "text_secondary": "#9E9EA1",
            "accent": "#BF5AF2",
            "accent_hover": "#A94AE2",
            "success": "#30D158",
            "border": "#38383A",
            "accent_text": "#FFFFFF",
            "gray": "#8E8E93",
            "hover": "#2A2A2C"
        })
        
        self.frame = ctk.CTkFrame(parent, fg_color=self.palette["bg_tertiary"], corner_radius=15)
        container = ctk.CTkFrame(self.frame, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=30, pady=30)
        
        header = ctk.CTkFrame(container, fg_color=self.palette["bg_secondary"], corner_radius=15, border_width=2, border_color=self.palette["border"])
        header.pack(fill="x", pady=(0, 20))
        
        # Load and display logo
        try:
            logo_path = get_resource_path("logo.png")
            if os.path.exists(logo_path):
                logo_image = Image.open(logo_path)
                logo_image = logo_image.resize((48, 48), Image.Resampling.LANCZOS)
                
                # Use CTkImage instead of PIL ImageTk for better compatibility
                logo_ctk_image = ctk.CTkImage(light_image=logo_image, dark_image=logo_image, size=(48, 48))
                
                logo_label = ctk.CTkLabel(
                    header,
                    image=logo_ctk_image,
                    text=""
                )
                logo_label.pack(pady=(20, 5))
            else:
                # Fallback to emoji if logo not found
                logo_label = ctk.CTkLabel(
                    header,
                    text="🎯",
                    font=ctk.CTkFont(size=48),
                    text_color=self.palette["accent"]
                )
                logo_label.pack(pady=(20, 5))
        except Exception as e:
            # Fallback to emoji if logo loading fails
            logo_label = ctk.CTkLabel(
                header,
                text="🎯",
                font=ctk.CTkFont(size=48),
                text_color=self.palette["accent"]
            )
            logo_label.pack(pady=(20, 5))
        
        title = ctk.CTkLabel(
            header, 
            text="Your Profile", 
            font=ctk.CTkFont(size=28, weight="bold"), 
            text_color=self.palette["accent"]
        )
        title.pack(pady=20)
        
        card = ctk.CTkFrame(
            container, 
            fg_color=self.palette["bg_tertiary"], 
            corner_radius=12, 
            border_width=2, 
            border_color=self.palette["border"]
        )
        card.pack(fill="x", padx=20, pady=20)
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=20, pady=20)
        
        avatar_frame = ctk.CTkFrame(inner, fg_color="transparent")
        avatar_frame.pack(pady=(0, 20))
        
        # Load and display logo as avatar
        try:
            logo_path = get_resource_path("logo.png")
            if os.path.exists(logo_path):
                logo_image = Image.open(logo_path)
                logo_image = logo_image.resize((64, 64), Image.Resampling.LANCZOS)
                
                # Use CTkImage instead of PIL ImageTk for better compatibility
                logo_ctk_image = ctk.CTkImage(light_image=logo_image, dark_image=logo_image, size=(64, 64))
                
                avatar_label = ctk.CTkLabel(
                    avatar_frame, 
                    image=logo_ctk_image, 
                    text=""
                )
                avatar_label.pack()
            else:
                # Fallback to emoji if logo not found
                avatar_label = ctk.CTkLabel(
                    avatar_frame, 
                    text="👤", 
                    font=ctk.CTkFont(size=64), 
                    text_color=self.palette["accent"]
                )
                avatar_label.pack()
        except Exception as e:
            # Fallback to emoji if logo loading fails
            avatar_label = ctk.CTkLabel(
                avatar_frame, 
                text="👤", 
                font=ctk.CTkFont(size=64), 
                text_color=self.palette["accent"]
            )
            avatar_label.pack()
        
        name_row = ctk.CTkFrame(inner, fg_color=self.palette["bg_secondary"], corner_radius=10)
        name_row.pack(fill="x", pady=(0, 10))
        name_label = ctk.CTkLabel(
            name_row, 
            text="Name", 
            font=ctk.CTkFont(size=16, weight="bold"), 
            text_color=self.palette["text_primary"]
        )
        name_label.pack(anchor="w", padx=15, pady=10)
        self.name_value_var = ctk.StringVar(value=self.password_manager.get_name() or "—")
        self.name_value = ctk.CTkLabel(
            name_row, 
            textvariable=self.name_value_var, 
            font=ctk.CTkFont(size=18), 
            text_color=self.palette["accent"]
        )
        self.name_value.pack(anchor="w", padx=15, pady=(0, 10))
        
        age_row = ctk.CTkFrame(inner, fg_color=self.palette["bg_secondary"], corner_radius=10)
        age_row.pack(fill="x", pady=(0, 20))
        age_label = ctk.CTkLabel(
            age_row, 
            text="Age", 
            font=ctk.CTkFont(size=16, weight="bold"), 
            text_color=self.palette["text_primary"]
        )
        age_label.pack(anchor="w", padx=15, pady=10)
        current_age = self.password_manager.get_age()
        self.age_value_var = ctk.StringVar(value=str(current_age) if current_age else "—")
        self.age_value = ctk.CTkLabel(
            age_row, 
            textvariable=self.age_value_var, 
            font=ctk.CTkFont(size=18), 
            text_color=self.palette["accent"]
        )
        self.age_value.pack(anchor="w", padx=15, pady=(0, 10))
        
        self.edit_block = ctk.CTkFrame(inner, fg_color=self.palette["bg_secondary"], corner_radius=12, border_width=2, border_color=self.palette["border"])
        
        actions = ctk.CTkFrame(container, fg_color="transparent")
        actions.pack(pady=20)
        
        self.edit_mode = False
        self.edit_btn = ctk.CTkButton(
            actions, 
            text="Edit Profile", 
            height=45, 
            font=ctk.CTkFont(size=16, weight="bold"), 
            fg_color=self.palette["accent"], 
            hover_color=self.palette["accent_hover"], 
            text_color=self.palette["accent_text"], 
            corner_radius=10,
            command=self.toggle_edit
        )
        self.edit_btn.pack(side="left", padx=(0, 15))
        
        close_btn = ctk.CTkButton(
            actions, 
            text="Close", 
            height=45, 
            font=ctk.CTkFont(size=16, weight="bold"), 
            fg_color=self.palette["gray"], 
            hover_color=self.palette["hover"], 
            text_color=self.palette["accent_text"], 
            corner_radius=10,
            command=lambda: self.on_close("close")
        )
        close_btn.pack(side="left")
        
    def toggle_edit(self):
        if not self.edit_mode:
            self.edit_mode = True
            self.edit_btn.configure(text="Save Changes", fg_color=self.palette["success"], hover_color=self.palette["accent_hover"])
            for w in self.edit_block.winfo_children():
                w.destroy()
            self.edit_block.pack(fill="x", pady=(20, 20))
            
            name_edit_label = ctk.CTkLabel(
                self.edit_block, 
                text="Edit Name", 
                font=ctk.CTkFont(size=14, weight="bold"), 
                text_color=self.palette["text_primary"]
            )
            name_edit_label.pack(anchor="w", padx=15, pady=(15, 5))
            self.name_entry = ctk.CTkEntry(
                self.edit_block, 
                placeholder_text="Enter your name...", 
                height=40, 
                font=ctk.CTkFont(size=14),
                fg_color=self.palette["bg_tertiary"],
                border_color=self.palette["border"],
                text_color=self.palette["text_primary"]
            )
            self.name_entry.insert(0, (self.password_manager.get_name() or "").strip())
            self.name_entry.pack(fill="x", padx=15, pady=(0, 15))
            
            age_edit_label = ctk.CTkLabel(
                self.edit_block, 
                text="Edit Age", 
                font=ctk.CTkFont(size=14, weight="bold"), 
                text_color=self.palette["text_primary"]
            )
            age_edit_label.pack(anchor="w", padx=15, pady=(0, 5))
            self.age_var = ctk.IntVar(value=max(10, min(100, self.password_manager.get_age() or 20)))
            self.age_slider = ctk.CTkSlider(
                self.edit_block, 
                from_=10, 
                to=100, 
                number_of_steps=90, 
                command=lambda v: self.age_var.set(int(float(v)))
            )
            self.age_slider.set(self.age_var.get())
            self.age_slider.pack(fill="x", padx=15, pady=(0, 5))
            self.age_val_lbl = ctk.CTkLabel(
                self.edit_block, 
                text=str(self.age_var.get()), 
                font=ctk.CTkFont(size=14), 
                text_color=self.palette["text_secondary"]
            )
            self.age_val_lbl.pack(anchor="e", padx=15, pady=(0, 15))
            self.age_slider.configure(command=lambda v: (self.age_var.set(int(float(v))), self.age_val_lbl.configure(text=str(int(float(v))))))
        else:
            new_name = self.name_entry.get().strip() if hasattr(self, 'name_entry') else ''
            new_age = self.age_var.get() if hasattr(self, 'age_var') else 0
            if new_name:
                self.password_manager.set_name(new_name)
                self.name_value_var.set(new_name)
            if 10 <= int(new_age) <= 100:
                self.password_manager.set_age(int(new_age))
                self.age_value_var.set(str(int(new_age)))
            if hasattr(self.parent, 'show_silent_notification'):
                self.parent.show_silent_notification("Profile updated.", notification_type="success")
            self.edit_mode = False
            self.edit_btn.configure(text="Edit Profile", fg_color=self.palette["accent"], hover_color=self.palette["accent_hover"])
            self.edit_block.pack_forget()
        
    def show(self):
        self.frame.pack(fill="both", expand=True, pady=(0, 20))
    
    def hide(self):
        self.frame.pack_forget()

class SplashScreen:
    def __init__(self, parent, on_complete, duration=780, palette=None):
        self.parent = parent
        self.on_complete = on_complete
        self.duration = duration
        self.palette = palette or {
            "bg_main": "#2C2C2E",
            "bg_secondary": "#1C1C1E",
            "bg_tertiary": "#2C2C2E",
            "text_secondary": "#9E9EA1",
            "accent": "#BF5AF2"
        }
        
        self.window = ctk.CTkToplevel()
        self.window.title("Wantro")
        self.window.geometry("640x420")
        self.window.resizable(False, False)
        self.window.overrideredirect(True)
        self.window.attributes('-topmost', True)
        self.window.attributes('-alpha', 0.0)
        
        # Set splash screen icon
        try:
            icon_path = get_resource_path("logo.ico")
            if os.path.exists(icon_path):
                self.window.iconbitmap(icon_path)
        except Exception as e:
            print(f"Could not set splash icon: {e}")
        
        self.window.update_idletasks()
        x = (self.window.winfo_screenwidth() // 2) - (640 // 2)
        y = (self.window.winfo_screenheight() // 2) - (420 // 2)
        self.window.geometry(f"640x420+{x}+{y}")
        
        self._build_ui()
        
        self._alpha = 0.0
        self._pulse_dir = 1
        self._spinner_idx = 0
        self._fade_step_ms = 16
        self._fade_delta = 0.06
        self._pulse_min = 76
        self._pulse_max = 88
        
    def _build_ui(self):
        outer = ctk.CTkFrame(self.window, fg_color=self.palette["bg_secondary"], corner_radius=24)
        outer.pack(fill="both", expand=True, padx=18, pady=18)
        
        card = ctk.CTkFrame(outer, fg_color=self.palette["bg_tertiary"], corner_radius=18)
        card.pack(fill="both", expand=True, padx=12, pady=12)
        
        top = ctk.CTkFrame(card, fg_color="transparent")
        top.pack(fill="both", expand=True, pady=(28, 0))
        top.pack_propagate(False)
        top.configure(height=240)
        
        # Load and display logo
        try:
            logo_path = get_resource_path("logo.png")
            print(f"Trying to load logo from: {logo_path}")
            if os.path.exists(logo_path):
                print(f"Logo found at: {logo_path}")
                logo_image = Image.open(logo_path)
                logo_image = logo_image.resize((120, 120), Image.Resampling.LANCZOS)
                
                # Use CTkImage instead of PIL ImageTk for better compatibility
                logo_ctk_image = ctk.CTkImage(light_image=logo_image, dark_image=logo_image, size=(120, 120))
                
                self.logo = ctk.CTkLabel(top, image=logo_ctk_image, text="", height=120)
                self.logo.pack(pady=(20, 8))
                
                # Set logo_font for pulse animation (even though we won't use it for text)
                self.logo_font = ctk.CTkFont(size=80, weight="bold")
            else:
                print(f"Logo not found at: {logo_path}")
                # Fallback to emoji if logo not found
                self.logo_font = ctk.CTkFont(size=80, weight="bold")
                self.logo = ctk.CTkLabel(top, text="🎯", font=self.logo_font, text_color=self.palette["accent"], height=120)
                self.logo.pack(pady=(20, 8))
        except Exception as e:
            print(f"Error loading logo: {e}")
            # Fallback to emoji if logo loading fails
            self.logo_font = ctk.CTkFont(size=80, weight="bold")
            self.logo = ctk.CTkLabel(top, text="🎯", font=self.logo_font, text_color=self.palette["accent"], height=120)
            self.logo.pack(pady=(20, 8))
        
        title = ctk.CTkLabel(top, text="Wantro", font=ctk.CTkFont(size=44, weight="bold"), text_color=self.palette["accent"])
        title.pack()
        
        tagline = ctk.CTkLabel(top, text="Your Personal Bucket List Tracker", font=ctk.CTkFont(size=18, weight="normal"), text_color=self.palette["text_secondary"])
        tagline.pack(pady=(0, 24))
        
        middle = ctk.CTkFrame(card, fg_color="transparent")
        middle.pack()
        
        self.spinner_frames = ["◐", "◓", "◑", "◒"]
        self.spinner = ctk.CTkLabel(middle, text=self.spinner_frames[0], font=ctk.CTkFont(size=28, weight="bold"), text_color=self.palette["accent"])
        self.spinner.pack(pady=(0, 6))
        
        self.loading_label = ctk.CTkLabel(middle, text="Loading...", font=ctk.CTkFont(size=14), text_color=self.palette["text_secondary"])
        self.loading_label.pack()
        
        bottom = ctk.CTkFrame(card, fg_color="transparent")
        bottom.pack(side="bottom", fill="x", padx=36, pady=28)
        
        self.progress = ctk.CTkProgressBar(bottom, width=420, height=10, mode="indeterminate", progress_color=self.palette["accent"])
        self.progress.pack(pady=8)
        self.progress.set(0)
        
    def _animate_spinner(self):
        self._spinner_idx = (self._spinner_idx + 1) % len(self.spinner_frames)
        self.spinner.configure(text=self.spinner_frames[self._spinner_idx])
        self.window.after(110, self._animate_spinner)
        
    def _pulse_logo(self):
        size = self.logo_font.cget("size")
        if size >= self._pulse_max:
            self._pulse_dir = -1
        elif size <= self._pulse_min:
            self._pulse_dir = 1
        self.logo_font.configure(size=size + self._pulse_dir)
        self.window.after(30, self._pulse_logo)
        
    def _fade_in(self):
        if self._alpha < 1.0:
            self._alpha = min(1.0, self._alpha + self._fade_delta)
            self.window.attributes('-alpha', self._alpha)
            self.window.after(self._fade_step_ms, self._fade_in)
        
    def _fade_out(self):
        if self._alpha > 0.0:
            self._alpha = max(0.0, self._alpha - self._fade_delta)
            self.window.attributes('-alpha', self._alpha)
            self.window.after(self._fade_step_ms, self._fade_out)
        else:
            try:
                self.window.destroy()
            finally:
                if callable(self.on_complete):
                    self.on_complete()
        
    def show(self):
        self.progress.start()
        self._animate_spinner()
        self._pulse_logo()
        self._fade_in()
        self.window.after(self.duration, self._fade_out)

class WantroApp:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("Wantro - Bucket List Tracker")
        self.root.geometry("1000x700")
        self.root.minsize(800, 600)
        
        # Set application icon
        try:
            icon_path = get_resource_path("logo.ico")
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
        except Exception as e:
            print(f"Could not set icon: {e}")
        
        self._center_root_window()
        
        self.root.withdraw()
        
        self.password_manager = PasswordManager()
        
        self.palette = {
            "bg_main": "#2C2C2E",
            "bg_secondary": "#1C1C1E",
            "bg_tertiary": "#2C2C2E",
            "text_primary": "#FFFFFF",
            "text_secondary": "#9E9EA1",
            "text_tertiary": "#6C6C6F",
            "placeholder": "#6C6C6F",
            "border": "#38383A",
            "accent": "#BF5AF2",
            "success": "#30D158",
            "warning": "#FF9F0A",
            "error": "#FF453A",
            "gray": "#8E8E93",
            "hover": "#2A2A2C",
            "accent_hover": "#A94AE2",
            "error_bg": "#2A1515",
            "danger_hover": "#E53E3E",
            "accent_text": "#FFFFFF"
        }
        
        self.theme_mode = "dark"
        ctk.set_appearance_mode("dark")
        self.root.palette = self.palette
        
        self.splash = SplashScreen(self.root, on_complete=self._after_splash, palette=self.palette)
        self.splash.show()
    
    def _center_root_window(self):
        self.root.update_idletasks()
        try:
            width = self.root.winfo_width()
            height = self.root.winfo_height()
            if width <= 1 or height <= 1:
                raise ValueError
        except Exception:
            geo = self.root.winfo_geometry()
            parts = geo.split('+')[0].split('x')
            width = int(parts[0]) if parts and parts[0].isdigit() else 1000
            height = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 700
        
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width // 2) - (width // 2)
        y = (screen_height // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        
    def _after_splash(self):
        self.root.deiconify()
        self._center_root_window()
        
        if not self.authenticate():
            self.root.destroy()
            return
        
        self.items: List[Dict[str, Any]] = []
        self.data_file = os.path.join(os.path.expanduser("~"), "wantro_data.json")
        
        self.search_var = ctk.StringVar()
        self.search_var.trace("w", self.on_search_change)
        self.filtered_items = []
        
        self.settings_panel = None
        
        self.load_data()
        self.filtered_items = self.items.copy()
        
        self.create_widgets()
        
        # Bind resize event to update table layout
        self.root.bind('<Configure>', self.on_window_resize)
        
    def on_window_resize(self, event):
        # Only update if the main window is being resized (not child widgets)
        if event.widget == self.root:
            # Use after to avoid multiple rapid updates
            self.root.after(100, self.update_display)
        
    def authenticate(self):
        if not self.password_manager.is_password_set():
            dialog = PasswordDialog(self.root, is_setup=True)
            result = dialog.show()
            
            if result and isinstance(result, dict):
                self.password_manager.set_password(result["password"])
                self.password_manager.set_name(result["name"])
                self.password_manager.set_age(result["age"])
                return True
            else:
                return False
        else:
            dialog = PasswordDialog(
                self.root,
                is_setup=False,
                initial_name=self.password_manager.get_name(),
                verifier=self.password_manager.verify_password,
            )
            password = dialog.show()
            
            if password and self.password_manager.verify_password(password):
                return True
            else:
                return False
    
    def export_data(self):
        if not self.items:
            messagebox.showwarning("Warning", "No items to export.")
            return
            
        file_types = [
            ("JSON files", "*.json"),
            ("CSV files", "*.csv"),
            ("All files", "*.*")
        ]
        
        filename = filedialog.asksaveasfilename(
            title="Export Bucket List",
            defaultextension=".json",
            filetypes=file_types
        )
        
        if not filename:
            return
            
        try:
            if filename.lower().endswith('.json'):
                with open(filename, 'w') as f:
                    json.dump(self.items, f, indent=2)
                messagebox.showinfo("Success", f"Data exported to {filename}")
                
            elif filename.lower().endswith('.csv'):
                with open(filename, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(['Name', 'Description', 'Cost', 'Category'])
                    for item in self.items:
                        writer.writerow([
                            item['name'],
                            item['description'],
                            item['cost'],
                            item['category']
                        ])
                messagebox.showinfo("Success", f"Data exported to {filename}")
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export data: {str(e)}")
    
    def import_data(self):
        file_types = [
            ("JSON files", "*.json"),
            ("CSV files", "*.csv"),
            ("All files", "*.*")
        ]
        
        filename = filedialog.askopenfilename(
            title="Import Bucket List",
            filetypes=file_types
        )
        
        if not filename:
            return
            
        try:
            imported_items = []
            
            if filename.lower().endswith('.json'):
                with open(filename, 'r') as f:
                    imported_items = json.load(f)
                    
            elif filename.lower().endswith('.csv'):
                with open(filename, 'r', newline='', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        try:
                            cost = float(row.get('Cost', 0))
                        except ValueError:
                            cost = 0.0
                            
                        imported_items.append({
                            'name': row.get('Name', ''),
                            'description': row.get('Description', ''),
                            'cost': cost,
                            'category': row.get('Category', 'Short Term')
                        })
            
            if imported_items:
                self.items.extend(imported_items)
                self.save_data()
                self.filtered_items = self.items.copy()
                self.update_display()
                self.update_summary()
                messagebox.showinfo("Success", f"Imported {len(imported_items)} items")
            else:
                messagebox.showwarning("Warning", "No valid items found in file")
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to import data: {str(e)}")
    
    def on_search_change(self, *args):
        search_term = self.search_var.get().lower().strip()
        
        if not search_term:
            self.filtered_items = self.items.copy()
        else:
            self.filtered_items = [
                item for item in self.items
                if search_term in item['name'].lower() or 
                   search_term in item['description'].lower()
            ]
        
        self.update_display()
    
    def update_cost_label(self):
        if hasattr(self, 'cost_label'):
            self.cost_label.configure(text=f"Expected Cost ({self.password_manager.get_currency()}):")
    
    def update_summary(self):
        total_items = len(self.items)
        total_cost = sum(item['cost'] for item in self.items)
        currency = self.password_manager.get_currency()
        
        self.summary_label.configure(
            text=f"Total Items: {total_items} | Total Estimated Cost: {currency}{total_cost:.2f}"
        )
        
        self.update_cost_label()
    
    def on_profile_action(self, value):
        if value == "👤 Profile":
            self.open_profile()
        elif value == "⚙️ Settings":
            self.open_settings()
        elif value == "❌ Exit":
            if messagebox.askyesno("Exit", "Are you sure you want to exit?"):
                self.root.destroy()
        
        self.profile_var.set("👤 Profile")
    
    def open_profile(self):
        self.main_content_frame.pack_forget()
        self.profile_panel = ProfilePanel(self.root, self.password_manager, self.on_profile_close)
        self.profile_panel.show()
    
    def on_profile_close(self, result):
        if hasattr(self, 'profile_panel'):
            self.profile_panel.hide()
        self.main_content_frame.pack(fill="both", expand=True, pady=(0, 20))
        self.update_summary()
        self.update_display()
    
    def open_settings(self):
        self.main_content_frame.pack_forget()
        self.settings_panel = SettingsPanel(self.root, self.password_manager, self.on_settings_close)
        self.settings_panel.show()
        
    def on_settings_close(self, result):
        if result == "delete":
            self.root.destroy()
        else:
            self.settings_panel.hide()
            self.main_content_frame.pack(fill="both", expand=True, pady=(0, 20))
            self.update_summary()
            self.update_display()
        
    def create_widgets(self):
        self.main_content_frame = ctk.CTkFrame(self.root, fg_color=self.palette["bg_tertiary"])
        self.main_content_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Header with centered title/subtitle and profile button on the same line
        header_frame = ctk.CTkFrame(self.main_content_frame, fg_color=self.palette["bg_secondary"], corner_radius=8, height=50)
        header_frame.pack(fill="x", pady=(0, 10))
        
        header_content = ctk.CTkFrame(header_frame, fg_color="transparent")
        header_content.pack(fill="x", padx=20, pady=0)
        
        # Left spacer to balance the layout
        left_spacer = ctk.CTkFrame(header_content, fg_color="transparent", width=150)
        left_spacer.pack(side="left")
        
        # Centered title and subtitle
        title_frame = ctk.CTkFrame(header_content, fg_color="transparent", height=60)
        title_frame.pack(side="left", fill="x", expand=True)
        
        # Logo and title container
        logo_title_container = ctk.CTkFrame(title_frame, fg_color="transparent")
        logo_title_container.pack(anchor="center")
        
        # Load and display logo
        try:
            logo_path = get_resource_path("logo.png")
            print(f"Main header - Trying to load logo from: {logo_path}")
            if os.path.exists(logo_path):
                print(f"Main header - Logo found at: {logo_path}")
                logo_image = Image.open(logo_path)
                logo_image = logo_image.resize((80, 80), Image.Resampling.LANCZOS)
                
                # Use CTkImage instead of PIL ImageTk for better compatibility
                logo_ctk_image = ctk.CTkImage(light_image=logo_image, dark_image=logo_image, size=(60, 60))
                
                logo_label = ctk.CTkLabel(
                    logo_title_container,
                    image=logo_ctk_image,
                    text=""
                )
                logo_label.pack(side="left", padx=(0, 15))
            else:
                print(f"Main header - Logo not found at: {logo_path}")
                # Fallback to emoji if logo not found
                logo_label = ctk.CTkLabel(
                    logo_title_container,
                    text="🎯",
                    font=ctk.CTkFont(size=48),
                    text_color=self.palette["accent"]
                )
                logo_label.pack(side="left", padx=(0, 15))
        except Exception as e:
            print(f"Main header - Error loading logo: {e}")
            # Fallback to emoji if logo loading fails
            logo_label = ctk.CTkLabel(
                logo_title_container,
                text="🎯",
                font=ctk.CTkFont(size=48),
                text_color=self.palette["accent"]
            )
            logo_label.pack(side="left", padx=(0, 15))
        
        title_label = ctk.CTkLabel(
            logo_title_container, 
            text="Wantro", 
            font=ctk.CTkFont(size=32, weight="bold"),
            text_color=self.palette["accent"]
        )
        title_label.pack(side="left")
        
        subtitle_label = ctk.CTkLabel(
            title_frame,
            text="Your Personal Bucket List Tracker",
            font=ctk.CTkFont(size=20, weight="normal"),
            text_color=self.palette["text_secondary"]
        )
        subtitle_label.pack(anchor="center", pady=(5, 0))
        
        # Profile dropdown on the right
        profile_frame = ctk.CTkFrame(header_content, fg_color="transparent", width=150)
        profile_frame.configure(height=60)  
        profile_frame.pack(side="right")
        
        self.profile_var = ctk.StringVar(value="👤 Profile")
        self.profile_menu = ctk.CTkOptionMenu(
            profile_frame,
            values=["👤 Profile", "⚙️ Settings", "❌ Exit"],
            variable=self.profile_var,
            command=self.on_profile_action,
            height=40,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=self.palette["bg_tertiary"],
            button_color=self.palette["accent"],
            button_hover_color=self.palette["accent_hover"],
            text_color=self.palette["text_primary"],
            corner_radius=10,
            width=150
        )
        self.profile_menu.pack(pady=5)
        
        input_frame = ctk.CTkFrame(self.main_content_frame, fg_color=self.palette["bg_secondary"], corner_radius=15)
        input_frame.pack(fill="x", pady=(0, 10))
        
        input_title = ctk.CTkLabel(
            input_frame,
            text="Add New Item",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=self.palette["accent"]
        )
        input_title.pack(pady=(5, 5))
        
        fields_frame = ctk.CTkFrame(input_frame, fg_color="transparent")
        fields_frame.pack(fill="x", padx=20, pady=(0, 15))
        
        row1 = ctk.CTkFrame(fields_frame, fg_color="transparent")
        row1.pack(fill="x", pady=(0, 10))
        
        name_frame = ctk.CTkFrame(row1, fg_color="transparent")
        name_frame.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        name_label = ctk.CTkLabel(name_frame, text="Item Name:", font=ctk.CTkFont(size=14, weight="bold"), text_color=self.palette["text_primary"])
        name_label.pack(anchor="w")
        
        self.name_entry = ctk.CTkEntry(
            name_frame,
            placeholder_text="Enter item name...",
            height=40,
            font=ctk.CTkFont(size=14),
            fg_color=self.palette["bg_tertiary"],
            border_color=self.palette["border"],
            text_color=self.palette["text_primary"]
        )
        self.name_entry.pack(fill="x", pady=(5, 0))
        
        cost_frame = ctk.CTkFrame(row1, fg_color="transparent")
        cost_frame.pack(side="right", fill="x", expand=True, padx=(10, 0))
        
        self.cost_label = ctk.CTkLabel(cost_frame, text=f"Expected Cost ({self.password_manager.get_currency()}):", font=ctk.CTkFont(size=14, weight="bold"), text_color=self.palette["text_primary"])
        self.cost_label.pack(anchor="w")
        
        self.cost_entry = ctk.CTkEntry(
            cost_frame,
            placeholder_text="0.00",
            height=40,
            font=ctk.CTkFont(size=14),
            fg_color=self.palette["bg_tertiary"],
            border_color=self.palette["border"],
            text_color=self.palette["text_primary"]
        )
        self.cost_entry.pack(fill="x", pady=(5, 0))
        
        row2 = ctk.CTkFrame(fields_frame, fg_color="transparent")
        row2.pack(fill="x", pady=(0, 10))
        
        desc_frame = ctk.CTkFrame(row2, fg_color="transparent")
        desc_frame.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        desc_label = ctk.CTkLabel(desc_frame, text="Description:", font=ctk.CTkFont(size=14, weight="bold"), text_color=self.palette["text_primary"])
        desc_label.pack(anchor="w")
        
        self.desc_entry = ctk.CTkEntry(
            desc_frame,
            placeholder_text="Enter description...",
            height=40,
            font=ctk.CTkFont(size=14),
            fg_color=self.palette["bg_tertiary"],
            border_color=self.palette["border"],
            text_color=self.palette["text_primary"]
        )
        self.desc_entry.pack(fill="x", pady=(5, 0))
        
        category_frame = ctk.CTkFrame(row2, fg_color="transparent")
        category_frame.pack(side="right", fill="x", expand=True, padx=(10, 0))
        
        category_label = ctk.CTkLabel(category_frame, text="Category:", font=ctk.CTkFont(size=14, weight="bold"), text_color=self.palette["text_primary"])
        category_label.pack(anchor="w")
        
        self.category_var = ctk.StringVar(value="Short Term")
        self.category_menu = ctk.CTkOptionMenu(
            category_frame,
            values=["Short Term", "Long Term", "Recurring"],
            variable=self.category_var,
            height=40,
            font=ctk.CTkFont(size=14),
            fg_color=self.palette["bg_tertiary"],
            button_color=self.palette["accent"],
            button_hover_color=self.palette["accent_hover"],
            text_color=self.palette["text_primary"],
            corner_radius=10
        )
        self.category_menu.pack(fill="x", pady=(5, 0))
        
        button_frame = ctk.CTkFrame(input_frame, fg_color="transparent")
        button_frame.pack(pady=(0, 10))
        
        self.add_button = ctk.CTkButton(
            button_frame,
            text="Add Item",
            command=self.add_item,
            height=45,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color=self.palette["accent"],
            hover_color=self.palette["accent_hover"],
            text_color=self.palette["accent_text"],
            corner_radius=10
        )
        self.add_button.pack()
        
        list_frame = ctk.CTkFrame(self.main_content_frame, fg_color=self.palette["bg_secondary"], corner_radius=15)
        list_frame.pack(fill="both", expand=True)
        
        # Title and controls header
        list_header = ctk.CTkFrame(list_frame, fg_color="transparent")
        list_header.pack(fill="x", padx=20, pady=(10, 8))
        
        # Left side - Title
        list_title = ctk.CTkLabel(
            list_header,
            text="Your Bucket List",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=self.palette["accent"]
        )
        list_title.pack(side="left", padx=(0, 20))
        
        # Right side - Controls in organized layout
        controls_frame = ctk.CTkFrame(list_header, fg_color="transparent")
        controls_frame.pack(side="right")
        
        # Search controls (top row)
        search_frame = ctk.CTkFrame(controls_frame, fg_color="transparent")
        search_frame.pack(side="top", fill="x", pady=(0, 8))
        
        search_label = ctk.CTkLabel(
            search_frame,
            text="🔍 Search:",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=self.palette["text_secondary"]
        )
        search_label.pack(side="left", padx=(0, 8))
        
        self.search_entry = ctk.CTkEntry(
            search_frame,
            textvariable=self.search_var,
            placeholder_text="Search by name or description...",
            height=28,
            font=ctk.CTkFont(size=12),
            fg_color=self.palette["bg_tertiary"],
            border_color=self.palette["border"],
            text_color=self.palette["text_primary"],
            width=200
        )
        self.search_entry.pack(side="left")
        
        # Action controls (bottom row)
        action_frame = ctk.CTkFrame(controls_frame, fg_color="transparent")
        action_frame.pack(side="top", fill="x")
        
        # Sort controls
        sort_frame = ctk.CTkFrame(action_frame, fg_color="transparent")
        sort_frame.pack(side="left", padx=(0, 15))
        
        sort_label = ctk.CTkLabel(
            sort_frame, 
            text="Sort:", 
            font=ctk.CTkFont(size=12, weight="bold"), 
            text_color=self.palette["text_secondary"]
        )
        sort_label.pack(side="left", padx=(0, 8))
        
        self.sort_var = ctk.StringVar(value="Name")
        self.sort_menu = ctk.CTkOptionMenu(
            sort_frame,
            values=["Name", "Cost (Low-High)", "Cost (High-Low)", "Category"],
            variable=self.sort_var,
            command=self.on_sort_change,
            height=28,
            font=ctk.CTkFont(size=12),
            fg_color=self.palette["bg_tertiary"],
            button_color=self.palette["accent"],
            button_hover_color=self.palette["accent_hover"],
            text_color=self.palette["text_primary"],
            corner_radius=8,
            width=140
        )
        self.sort_menu.pack(side="left")
        
        # Export/Import buttons
        export_btn = ctk.CTkButton(
            action_frame,
            text="📤 Export",
            command=self.export_data,
            height=28,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color=self.palette["accent"],
            hover_color=self.palette["accent_hover"],
            text_color=self.palette["accent_text"],
            corner_radius=8,
            width=70
        )
        export_btn.pack(side="right", padx=(0, 8))
        
        import_btn = ctk.CTkButton(
            action_frame,
            text="📥 Import",
            command=self.import_data,
            height=28,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color=self.palette["accent"],
            hover_color=self.palette["accent_hover"],
            text_color=self.palette["accent_text"],
            corner_radius=8,
            width=70
        )
        import_btn.pack(side="right")
        
        self.items_container = ctk.CTkScrollableFrame(
            list_frame,
            fg_color="transparent",
            height=300
        )
        self.items_container.pack(fill="both", expand=True, padx=20, pady=(0, 10))
        
        summary_frame = ctk.CTkFrame(list_frame, fg_color=self.palette["bg_secondary"], corner_radius=10, height=35)
        summary_frame.pack(fill="x", padx=20, pady=(5, 10))
        summary_frame.pack_propagate(False)
        
        self.summary_label = ctk.CTkLabel(
            summary_frame,
            text="Total Items: 0 | Total Estimated Cost: $0.00",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=self.palette["accent"]
        )
        self.summary_label.pack(expand=True, pady=8)
        
        self.update_display()
        self.update_summary()
        
    def add_item(self):
        name = self.name_entry.get().strip()
        description = self.desc_entry.get().strip()
        cost_str = self.cost_entry.get().strip()
        category = self.category_var.get()
        
        if not name:
            messagebox.showerror("Error", "Please enter an item name.")
            return
            
        try:
            cost = float(cost_str) if cost_str else 0.0
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid cost (number).")
            return
        
        new_item = {
            "name": name,
            "description": description,
            "cost": cost,
            "category": category
        }
        
        self.items.append(new_item)

        if not self.save_data():
            self.items.pop()
            messagebox.showerror("Error", "Could not save this item. It was not added.")
            return
        
        self.filtered_items = self.items.copy()
        self.update_display()
        self.update_summary()
        
        self.name_entry.delete(0, "end")
        self.desc_entry.delete(0, "end")
        self.cost_entry.delete(0, "end")
        
        self.show_silent_notification(f"Added '{name}' to your bucket list!", notification_type="success")
        
    def show_silent_notification(self, message: str, notification_type: str = "default"):
        notification_color = self.palette["accent"]
        if notification_type == "success":
            notification_color = self.palette["success"]
        elif notification_type == "error":
            notification_color = self.palette["error"]
        
        notification_frame = ctk.CTkFrame(self.root, fg_color=notification_color, corner_radius=10)
        notification_frame.place(relx=0.5, rely=0.1, anchor="center")
        
        notification_label = ctk.CTkLabel(
            notification_frame,
            text=message,
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=self.palette["accent_text"]
        )
        notification_label.pack(padx=20, pady=15)
        
        self.root.after(2000, notification_frame.destroy)
        
    def sort_items(self, sort_type: str):
        if sort_type == "Name":
            self.items.sort(key=lambda x: x["name"].lower())
        elif sort_type == "Cost (Low-High)":
            self.items.sort(key=lambda x: x["cost"])
        elif sort_type == "Cost (High-Low)":
            self.items.sort(key=lambda x: x["cost"], reverse=True)
        elif sort_type == "Category":
            self.items.sort(key=lambda x: x["category"])
            
        self.on_search_change()
    
    def on_sort_change(self, value):
        self.sort_items(value)
        
    def delete_item(self, index: int):
        if 0 <= index < len(self.filtered_items):
            item_name = self.filtered_items[index]["name"]
            if messagebox.askyesno(
                "🗑️ Confirm Deletion", 
                f"Are you sure you want to delete '{item_name}'?\n\nThis action cannot be undone!",
                icon="warning"
            ):
                for i, item in enumerate(self.items):
                    if item == self.filtered_items[index]:
                        del self.items[i]
                        break
                self.save_data()
                self.filtered_items = self.items.copy()
                self.on_search_change()
                self.update_summary()
                
                self.show_silent_notification(f"Deleted '{item_name}'.", notification_type="error")
        
    def update_display(self):
        for widget in self.items_container.winfo_children():
            widget.destroy()
            
        if not self.filtered_items:
            if not self.items:
                empty_label = ctk.CTkLabel(
                    self.items_container,
                    text="No items in your bucket list yet.\nAdd your first item above!",
                    font=ctk.CTkFont(size=16),
                    text_color=self.palette["text_secondary"],
                    wraplength=400
                )
                empty_label.pack(pady=50)
            else:
                empty_label = ctk.CTkLabel(
                    self.items_container,
                    text="No items match your search.\nTry a different search term.",
                    font=ctk.CTkFont(size=16),
                    text_color=self.palette["text_secondary"],
                    wraplength=400
                )
                empty_label.pack(pady=50)
            return
            
        # Calculate column widths based on container width
        container_width = self.items_container.winfo_width()
        if container_width <= 1:  # If not yet rendered, use default
            container_width = 1000
        
        # Define column proportions (percentages of total width)
        col_proportions = [0.35, 0.35, 0.12, 0.12, 0.085]  # Name, Description, Cost, Category, Actions
        col_widths = [int(container_width * prop) for prop in col_proportions]
        
        # Ensure minimum widths for readability
        min_widths = [200, 200, 80, 80, 60]
        for i in range(len(col_widths)):
            col_widths[i] = max(col_widths[i], min_widths[i])
        
        # Create table header with better styling
        header_frame = ctk.CTkFrame(self.items_container, fg_color=self.palette["bg_secondary"], corner_radius=8, height=45)
        header_frame.pack(fill="x", pady=(0, 8))
        header_frame.pack_propagate(False)
        
        headers = ["Name", "Description", "Cost", "Category", "Actions"]
        
        # Create header labels with proper spacing and better alignment using grid
        for i, (header, w) in enumerate(zip(headers, col_widths)):
            label = ctk.CTkLabel(
                header_frame,
                text=header,
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color=self.palette["accent"],
                width=w,
                anchor="w",
                padx=15
            )
            label.grid(row=0, column=i, sticky="ew", padx=(15 if i == 0 else 0, 15 if i == len(headers)-1 else 0))
            
        # Configure grid column weights for proper distribution
        for i in range(len(headers)):
            header_frame.grid_columnconfigure(i, weight=1)
            
        # Create item rows with alternating colors and better spacing using grid
        for i, item in enumerate(self.filtered_items):
            # Alternate row colors for better readability
            row_color = self.palette["bg_tertiary"] if i % 2 == 0 else self.palette["bg_secondary"]
            item_frame = ctk.CTkFrame(self.items_container, fg_color=row_color, corner_radius=6, height=55)
            item_frame.pack(fill="x", pady=1)
            item_frame.pack_propagate(False)
            
            # Configure grid columns for this row
            for col in range(5):
                item_frame.grid_columnconfigure(col, weight=1)
            
            # Name column
            name_label = ctk.CTkLabel(
                item_frame,
                text=item["name"],
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color=self.palette["text_primary"],
                width=col_widths[0],
                anchor="w",
                wraplength=col_widths[0] - 30,
                padx=15
            )
            name_label.grid(row=0, column=0, sticky="ew", padx=(15, 0))
            
            # Description column
            desc_label = ctk.CTkLabel(
                item_frame,
                text=item["description"] if item["description"] else "—",
                font=ctk.CTkFont(size=12),
                text_color=self.palette["text_secondary"],
                width=col_widths[1],
                anchor="w",
                wraplength=col_widths[1] - 30,
                padx=15
            )
            desc_label.grid(row=0, column=1, sticky="ew", padx=15)
            
            # Cost column
            currency = self.password_manager.get_currency()
            cost_label = ctk.CTkLabel(
                item_frame,
                text=f"{currency}{item['cost']:.2f}",
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=self.palette["accent"],
                width=col_widths[2],
                anchor="w",
                padx=15
            )
            cost_label.grid(row=0, column=2, sticky="ew", padx=15)
            
            # Category column
            category_label = ctk.CTkLabel(
                item_frame,
                text=item["category"],
                font=ctk.CTkFont(size=12),
                text_color=self.palette["text_secondary"],
                width=col_widths[3],
                anchor="w",
                padx=15
            )
            category_label.grid(row=0, column=3, sticky="ew", padx=15)
            
            # Actions column (delete button)
            delete_btn = ctk.CTkButton(
                item_frame,
                text="🗑️",
                command=lambda idx=i: self.delete_item(idx),
                width=col_widths[4],
                height=28,
                font=ctk.CTkFont(size=12),
                fg_color=self.palette["error"],
                hover_color=self.palette["danger_hover"],
                text_color=self.palette["accent_text"],
                corner_radius=6
            )
            delete_btn.grid(row=0, column=4, sticky="ew", padx=(0, 15))
            
    def load_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    self.items = json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                self.items = []
        else:
            self.items = []
            
    def save_data(self):
        try:
            with open(self.data_file, 'w') as f:
                json.dump(self.items, f, indent=2)
            return True
        except Exception as e:
            print(f"Error saving data: {e}")
            return False
            
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = WantroApp()
    app.run()