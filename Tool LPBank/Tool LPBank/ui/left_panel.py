import tkinter as tk
from tkinter import ttk
from ui.styles import AppStyles
from utils.validators import validate_ip_input
from config import COLORS

class LeftPanel(tk.Frame):
    def __init__(self, parent, device_manager, callbacks):
        super().__init__(parent, bd=2, relief=tk.SOLID, width=280, bg=COLORS["main_bg"])
        self.device_manager = device_manager
        self.callbacks = callbacks # Dictionary of callbacks: on_add, on_delete, on_import, on_reboot_all, on_install_all, on_ping_all, on_launch_all
        
        self.ip_var = tk.StringVar()
        self.apk_path = tk.StringVar()
        self.select_all_var = tk.BooleanVar()
        
        self.setup_ui()

    def setup_ui(self):
        self.grid_columnconfigure(0, weight=1, uniform="btn")
        self.grid_columnconfigure(1, weight=1, uniform="btn")
        self.grid_rowconfigure(5, weight=1)
        self.grid_propagate(False)

        btn_config = AppStyles.get_button_config()
        entry_config = AppStyles.get_entry_config()

        # IP Entry
        vcmd = (self.register(validate_ip_input), "%P")
        self.ip_entry = tk.Entry(self, textvariable=self.ip_var, validate="key", validatecommand=vcmd, **entry_config)
        self.ip_entry.grid(row=0, column=0, columnspan=2, padx=(5, 2), pady=(10, 2), sticky="ew")
        self.ip_entry.bind("<Return>", lambda e: self.callbacks["on_add"](self.ip_var.get()))

        # Buttons
        self.btn_delete = tk.Button(self, text="Xóa IP", command=self.on_delete_clicked, **btn_config)
        self.btn_delete.grid(row=1, column=0, padx=(2, 5), pady=2, sticky="ew")
        
        self.btn_add = tk.Button(self, text="Thêm IP", command=lambda: self.callbacks["on_add"](self.ip_var.get()), **btn_config)
        self.btn_add.grid(row=1, column=1, padx=5, pady=2, sticky="ew")
        
        self.btn_import = tk.Button(self, text="Nhập danh sách", command=self.callbacks["on_import"], **btn_config)
        self.btn_import.grid(row=2, column=0, columnspan=2, padx=10, pady=2, sticky="ew")

        tk.Label(self, text="Danh sách IP", font=("Arial", 10, "bold"), bg=COLORS["main_bg"], fg=COLORS["text_white"]).grid(row=3, column=0, padx=10, pady=(10, 2), sticky="w")
        
        self.select_all_cb = tk.Checkbutton(self, text="Chọn toàn bộ", variable=self.select_all_var, command=self.on_select_all_toggled,
                                            bg=COLORS["main_bg"], fg=COLORS["text_white"], selectcolor=COLORS["theme_color"], 
                                            activebackground=COLORS["highlight"], activeforeground=COLORS["theme_color"], font=("Arial", 10, "bold"))
        self.select_all_cb.grid(row=4, column=0, padx=10, pady=(10, 2), sticky="w")

        # Listbox
        self.ip_listbox = tk.Listbox(self, height=5, bg=COLORS["secondary_bg"], fg=COLORS["text_white"], 
                                    selectbackground=COLORS["theme_color"], selectforeground=COLORS["main_bg"], 
                                    relief="solid", bd=2, font=("Arial", 10, "bold"), 
                                    highlightbackground=COLORS["theme_color"], highlightcolor=COLORS["theme_color"], 
                                    highlightthickness=2)
        self.ip_listbox.grid(row=5, column=0, columnspan=2, padx=10, pady=2, sticky="nsew")

        # APK Section
        self.apk_entry = tk.Entry(self, textvariable=self.apk_path, **entry_config)
        self.apk_entry.grid(row=6, column=0, columnspan=2, padx=10, pady=(10, 2), sticky="ew")
        
        self.btn_browse = tk.Button(self, text="Chọn file cài đặt (.apk)", command=self.callbacks["on_browse_apk"], **btn_config)
        self.btn_browse.grid(row=7, column=0, columnspan=2, padx=10, pady=2, sticky="ew")
        
        # Batch Buttons
        self.btn_reboot_all = tk.Button(self, text="Reboot danh sách IP", command=self.callbacks["on_reboot_all"], **btn_config)
        self.btn_reboot_all.grid(row=8, column=0, columnspan=2, padx=10, pady=2, sticky="ew")
        
        self.btn_install_all = tk.Button(self, text="Cài APK danh sách IP", command=self.callbacks["on_install_all"], **btn_config)
        self.btn_install_all.grid(row=9, column=0, columnspan=2, padx=10, pady=2, sticky="ew")
        
        self.btn_ping_all = tk.Button(self, text="Ping danh sách IP", command=self.callbacks["on_ping_all"], **btn_config)
        self.btn_ping_all.grid(row=10, column=0, columnspan=2, padx=10, pady=2, sticky="ew")
        
        self.btn_launch_all = tk.Button(self, text="Bật App danh sách IP", command=self.callbacks["on_launch_all"], **btn_config)
        self.btn_launch_all.grid(row=11, column=0, columnspan=2, padx=10, pady=2, sticky="ew")

    def set_state(self, running, active_type=None):
        """Khóa/Mở các chức năng dựa trên trạng thái chạy"""
        state = tk.DISABLED if running else tk.NORMAL
        
        # Luôn khóa các nút quản lý IP khi đang chạy batch
        self.btn_delete.config(state=state)
        self.btn_add.config(state=state)
        self.btn_import.config(state=state)
        self.select_all_cb.config(state=state)
        self.ip_entry.config(state=state)
        self.apk_entry.config(state=state)
        self.btn_browse.config(state=state)
        
        # Xử lý các nút Batch
        batch_buttons = {
            "reboot": (self.btn_reboot_all, "Reboot danh sách IP", "Dừng Reboot"),
            "install": (self.btn_install_all, "Cài APK danh sách IP", "Dừng Cài"),
            "ping": (self.btn_ping_all, "Ping danh sách IP", "Dừng Ping"),
            "launch": (self.btn_launch_all, "Bật App danh sách IP", "Dừng Bật")
        }
        
        for btype, (btn, start_text, stop_text) in batch_buttons.items():
            if not running:
                btn.config(state=tk.NORMAL, text=start_text)
            else:
                if active_type == btype:
                    btn.config(state=tk.NORMAL, text=stop_text)
                else:
                    btn.config(state=tk.DISABLED, text=start_text)

    def on_delete_clicked(self):
        if self.select_all_var.get():
            self.callbacks["on_delete"](all_ips=True)
            self.select_all_var.set(False)
        else:
            selected_indices = self.ip_listbox.curselection()
            if selected_indices:
                ips = [self.ip_listbox.get(i) for i in selected_indices]
                self.callbacks["on_delete"](ips=ips)

    def on_select_all_toggled(self):
        if self.select_all_var.get():
            self.ip_listbox.select_set(0, tk.END)
        else:
            self.ip_listbox.select_clear(0, tk.END)

    def update_listbox(self, ip_list):
        self.ip_listbox.delete(0, tk.END)
        for ip in ip_list:
            self.ip_listbox.insert(tk.END, ip)

    def get_selected_ips(self):
        indices = self.ip_listbox.curselection()
        return [self.ip_listbox.get(i) for i in indices]
        
    def set_apk_path(self, path):
        self.apk_path.set(path)
        
    def get_apk_path(self):
        return self.apk_path.get()

    def get_widgets(self):
        """Trả về dictionary các widget để UIStateManager quản lý"""
        return {
            'btn_delete': self.btn_delete,
            'btn_add': self.btn_add,
            'btn_import': self.btn_import,
            'select_all_cb': self.select_all_cb,
            'ip_entry': self.ip_entry,
            'apk_entry': self.apk_entry,
            'btn_browse': self.btn_browse,
            'btn_reboot_all': self.btn_reboot_all,
            'btn_install_all': self.btn_install_all,
            'btn_ping_all': self.btn_ping_all,
            'btn_launch_all': self.btn_launch_all
        }
