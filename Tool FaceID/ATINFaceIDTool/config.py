import os
import sys

VERSION = "1.0.0"

# Color Palette
COLORS = {
    "main_bg": "#191970",       # Midnight Blue
    "theme_color": "#FFA500",   # Orange
    "secondary_bg": "#000000",   # Black
    "button_bg": "#505050",
    "button_active": "#606060",
    "text_white": "#ffffff",
    "text_gray": "#888888",
    "highlight": "#222222"
}

# App Configuration
APP_CONFIG = {
    "title": f"ATIN FaceID Tool v{VERSION}",
    "geometry": "900x400",
    "min_width_left": 260,
    "min_width_middle": 300,
    "min_width_right": 300,
    "timeout_seconds": 2,
    "adb_timeout": 5,
    "ping_timeout": 1000,
    "ping_count": 4
}

# Paths
def resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller"""
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), relative_path)

PATHS = {
    "adb": resource_path(os.path.join("scrcpy", "adb.exe")),
    "scrcpy": resource_path(os.path.join("scrcpy", "scrcpy.exe")),
    "icon": resource_path("icon.ico"),
    "logo": resource_path("logo.png") # Default logo name
}
