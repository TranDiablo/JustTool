import tkinter as tk
from ui.styles import AppStyles
from config import COLORS

class MiddlePanel(tk.Frame):
    def __init__(self, parent, callbacks):
        super().__init__(parent, bd=2, relief=tk.SOLID, width=280, bg=COLORS["main_bg"])
        self.callbacks = callbacks # on_connect, on_install, on_view_screen, on_open_app, on_reboot, on_get_pin, on_clear_log, on_show_guide
        self.setup_ui()

    def setup_ui(self):
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.grid_propagate(False)

        btn_config = AppStyles.get_button_config()

        # Button Grid
        self.button_frame = tk.Frame(self, bg=COLORS["main_bg"])
        self.button_frame.grid(row=0, column=0, sticky="ew", pady=(30, 5), padx=10)
        self.button_frame.grid_columnconfigure(0, weight=1)
        self.button_frame.grid_columnconfigure(1, weight=1)

        self.connect_btn = tk.Button(self.button_frame, text="Kết nối", width=15, command=self.callbacks["on_connect"], **btn_config)
        self.connect_btn.grid(row=0, column=0, padx=5, pady=5, sticky="ew")

        self.install_btn = tk.Button(self.button_frame, text="Cài đặt", width=15, command=self.callbacks["on_install"], **btn_config)
        self.install_btn.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        self.view_screen_btn = tk.Button(self.button_frame, text="Xem màn", width=15, command=self.callbacks["on_view_screen"], **btn_config)
        self.view_screen_btn.grid(row=1, column=0, padx=5, pady=5, sticky="ew")

        self.open_app_btn = tk.Button(self.button_frame, text="Bật App", width=15, command=self.callbacks["on_open_app"], **btn_config)
        self.open_app_btn.grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        self.reboot_btn = tk.Button(self.button_frame, text="Reboot", width=15, command=self.callbacks["on_reboot"], **btn_config)
        self.reboot_btn.grid(row=2, column=0, padx=5, pady=5, sticky="ew")

        self.pin_btn = tk.Button(self.button_frame, text="PIN", width=15, command=self.callbacks["on_get_pin"], **btn_config)
        self.pin_btn.grid(row=2, column=1, padx=5, pady=5, sticky="ew")

        # Log Section
        self.log_frame = tk.Frame(self, bg=COLORS["main_bg"])
        self.log_frame.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")
        self.log_frame.grid_rowconfigure(0, weight=1)
        self.log_frame.grid_columnconfigure(0, weight=1)

        self.log_text = tk.Text(self.log_frame, height=8, bg=COLORS["secondary_bg"], fg=COLORS["text_white"],
                                insertbackground=COLORS["text_white"], relief="solid", bd=2, font=("Arial", 10, "bold"),
                                highlightbackground=COLORS["theme_color"], highlightcolor=COLORS["theme_color"], 
                                highlightthickness=2, cursor="arrow")
        self.log_text.grid(row=0, column=0, sticky="nsew")
        self.log_text.config(state=tk.DISABLED)

        tk.Button(self.log_frame, text="Xóa Log", command=self.callbacks["on_clear_log"], 
                  bg=COLORS["button_bg"], fg=COLORS["text_white"], relief="solid", bd=1, 
                  activebackground=COLORS["button_active"], activeforeground=COLORS["text_white"], 
                  font=("Arial", 8, "bold")).grid(row=1, column=0, padx=0, pady=(5, 0), sticky="e")

        tk.Button(self.log_frame, text="Hướng dẫn", command=self.callbacks["on_show_guide"],
                  bg=COLORS["button_bg"], fg=COLORS["text_white"], relief="solid", bd=1, 
                  activebackground=COLORS["button_active"], activeforeground=COLORS["text_white"], 
                  font=("Arial", 8, "bold")).grid(row=1, column=0, padx=0, pady=(5, 0), sticky="w")

    def append_log(self, message):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

    def clear_log(self):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state=tk.DISABLED)

    def set_state(self, running):
        """Khóa/Mở các nút điều khiển đơn lẻ"""
        state = tk.DISABLED if running else tk.NORMAL
        
        self.connect_btn.config(state=state)
        self.install_btn.config(state=state)
        self.view_screen_btn.config(state=state)
        self.open_app_btn.config(state=state)
        self.reboot_btn.config(state=state)
        self.pin_btn.config(state=state)

    def update_connect_btn(self, connected):
        self.connect_btn.config(text="Ngắt kết nối" if connected else "Kết nối")

    def get_widgets(self):
        """Trả về dictionary các widget để UIStateManager quản lý"""
        return {
            'connect_btn': self.connect_btn,
            'install_btn': self.install_btn,
            'view_screen_btn': self.view_screen_btn,
            'open_app_btn': self.open_app_btn,
            'reboot_btn': self.reboot_btn,
            'pin_btn': self.pin_btn
        }
