import tkinter as tk
from tkinter import ttk
from config import COLORS

class AppStyles:
    @staticmethod
    def apply_theme(root):
        """Áp dụng theme DarkMode cho ứng dụng"""
        root.configure(bg=COLORS["main_bg"])
        style = ttk.Style()
        style.theme_use("clam")
        
        # Configure TButton
        style.configure(
            "TButton",
            background=COLORS["secondary_bg"],
            foreground=COLORS["text_white"],
            borderwidth=2,
            relief="solid",
            font=("Arial", 10, "bold"),
            bordercolor=COLORS["theme_color"],
        )
        style.map("TButton", background=[("active", COLORS["highlight"])])
        
        # Configure TLabel
        style.configure(
            "TLabel",
            background=COLORS["main_bg"],
            foreground=COLORS["text_white"],
            font=("Arial", 10, "bold"),
        )
        
        # Configure TEntry
        style.configure(
            "TEntry",
            fieldbackground=COLORS["secondary_bg"],
            foreground=COLORS["text_white"],
            borderwidth=2,
            font=("Arial", 10, "bold"),
            bordercolor=COLORS["theme_color"],
        )
        
        return style

    @staticmethod
    def get_button_config():
        """Cấu hình cho tk.Button (không dùng ttk)"""
        return {
            "bg": COLORS["button_bg"],
            "fg": COLORS["text_white"],
            "relief": "solid",
            "bd": 1,
            "activebackground": COLORS["button_active"],
            "activeforeground": COLORS["text_white"],
            "font": ("Arial", 10, "bold")
        }

    @staticmethod
    def get_entry_config():
        """Cấu hình cho tk.Entry"""
        return {
            "bg": COLORS["secondary_bg"],
            "fg": COLORS["text_white"],
            "insertbackground": COLORS["text_white"],
            "relief": "solid",
            "bd": 2,
            "font": ("Arial", 10, "bold"),
            "highlightbackground": COLORS["theme_color"],
            "highlightcolor": COLORS["theme_color"],
            "highlightthickness": 2,
        }
