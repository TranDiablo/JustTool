import os
import sys
import tkinter as tk
from config import resource_path

def set_application_icon(root):
    """Thiết lập icon cho ứng dụng một cách linh hoạt"""
    icon_paths = [
        resource_path("icon.ico"),  # Cùng thư mục với script/exe
        os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "..", "icon.ico"
        ),  # Thư mục cha
        os.path.join(os.getcwd(), "icon.ico"),  # Thư mục hiện tại
        "icon.ico",  # Thư mục gốc
    ]

    for icon_path in icon_paths:
        if os.path.exists(icon_path):
            try:
                root.iconbitmap(icon_path)
                break  # Thành công thì dừng
            except Exception:
                continue  # Lỗi thì thử path tiếp theo
