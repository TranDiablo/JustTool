import os
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False


def resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller"""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    
    # Try multiple common locations for resources
    possible_paths = [
        os.path.join(base_path, relative_path),
        os.path.join(os.path.dirname(os.path.abspath(__file__)), relative_path),
        os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), relative_path),
        os.path.join(os.getcwd(), relative_path),
        # Specifically for the icon in App folder
        os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "App", os.path.basename(relative_path)),
        # For the logo in Code folder
        os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Code", os.path.basename(relative_path)),
    ]

    
    for path in possible_paths:
        if os.path.exists(path):
            return path
    return os.path.join(base_path, relative_path)

class MiniInstallerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ATIN - Mini APK Installer")
        self.root.geometry("480x520")
        self.root.resizable(False, False)
        
        # Color Theme (from ATINApkTool.py)
        self.main_bg = "#191970"      # Midnight Blue
        self.theme_color = "#FFA500"   # Orange
        self.secondary_bg = "#000000"  # Black
        self.text_color = "#FFFFFF"    # White
        self.accent_color = "#4CAF50"  # Green
        self.highlight_color = "#FFFF00" # Yellow
        
        self.root.configure(bg=self.main_bg)

        
        # Set Icon
        self.set_icon()
        
        # ADB path
        self.adb_exe = resource_path(os.path.join("scrcpy", "adb.exe"))
        if not os.path.exists(self.adb_exe):
            self.adb_exe = resource_path("adb.exe")

        # Styling
        self.style = ttk.Style()
        self.style.theme_use("clam")
        
        # Header Section
        header_frame = tk.Frame(root, bg=self.main_bg)
        header_frame.pack(fill=tk.X, pady=(15, 10))
        
        # Add Logo
        self.add_logo(header_frame)

        
        tk.Label(
            header_frame, 
            text="ATIN MINI INSTALLER", 
            font=("Segoe UI", 18, "bold"), 
            bg=self.main_bg, 
            fg=self.theme_color
        ).pack()
        
        tk.Label(
            header_frame, 
            text="Update ứng dụng máy chấm công FaceID", 
            font=("Segoe UI", 9), 
            bg=self.main_bg, 
            fg="#AAAAAA"
        ).pack()

        # Main Content Container
        main_frame = tk.Frame(root, bg=self.main_bg, padx=35)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # IP Address Section
        ip_label_frame = tk.Frame(main_frame, bg=self.main_bg)
        ip_label_frame.pack(fill=tk.X, pady=(10, 2))
        
        tk.Label(ip_label_frame, text="Địa chỉ IP thiết bị:", font=("Segoe UI", 10, "bold"), bg=self.main_bg, fg=self.text_color).pack(side=tk.LEFT)
        
        ip_entry_frame = tk.Frame(main_frame, bg=self.main_bg)
        ip_entry_frame.pack(fill=tk.X, pady=(0, 15))
        
        vcmd = (root.register(self.validate_ip_input), "%P")
        self.ip_entry = tk.Entry(
            ip_entry_frame, 
            font=("Segoe UI", 11), 
            bg=self.secondary_bg, 
            fg=self.text_color,
            insertbackground=self.text_color,
            relief="solid",
            bd=2,
            highlightbackground=self.theme_color,
            highlightcolor=self.theme_color,
            highlightthickness=1,
            validate="key", 
            validatecommand=vcmd
        )
        self.ip_entry.pack(fill=tk.X, expand=True)

        # APK Path Section
        tk.Label(main_frame, text="Đường dẫn file APK (Click để chọn):", font=("Segoe UI", 10, "bold"), bg=self.main_bg, fg=self.text_color).pack(anchor="w", pady=(5, 2))
        
        file_frame = tk.Frame(main_frame, bg=self.main_bg)
        file_frame.pack(fill=tk.X, pady=(0, 20))
        
        self.apk_path_var = tk.StringVar(value="Chạm để chọn file APK...")
        self.apk_entry = tk.Entry(
            file_frame, 
            font=("Segoe UI", 11, "bold"), 
            bg=self.secondary_bg, 
            fg=self.highlight_color,
            readonlybackground=self.secondary_bg,
            insertbackground=self.highlight_color,
            relief="solid",
            bd=2,
            highlightbackground=self.theme_color,
            highlightcolor=self.theme_color,
            highlightthickness=1,
            cursor="hand2",
            textvariable=self.apk_path_var,
            state="readonly"
        )

        self.apk_entry.pack(fill=tk.X, expand=True)
        # Trace for auto-locking
        self.apk_path_var.trace_add("write", self.update_install_btn_state)
        # Bind click to browse
        self.apk_entry.bind("<Button-1>", lambda e: self.browse_apk())

        # Log Header
        log_header_frame = tk.Frame(main_frame, bg=self.main_bg)
        log_header_frame.pack(fill=tk.X)
        
        tk.Label(log_header_frame, text="Nhật ký hoạt động:", font=("Segoe UI", 9, "italic"), bg=self.main_bg, fg="#888888").pack(side=tk.LEFT)
        
        self.guide_btn = tk.Button(
            log_header_frame, 
            text="Hướng dẫn sử dụng", 
            command=self.show_guide,
            bg=self.main_bg,
            fg=self.theme_color,
            bd=0,
            font=("Segoe UI", 9, "bold", "underline"),
            cursor="hand2",
            activebackground=self.main_bg,
            activeforeground=self.text_color
        )
        self.guide_btn.pack(side=tk.RIGHT)

        # Status/Log Area
        self.log_text = tk.Text(
            main_frame, 
            height=8, 
            font=("Consolas", 9), 
            bg=self.secondary_bg, 
            fg="#00FF00", # Terminal green
            relief="solid",
            bd=1,
            padx=5,
            pady=5,
            state=tk.DISABLED
        )
        self.log_text.pack(fill=tk.BOTH, expand=True, pady=(2, 15))

        # Bottom Action Bar
        btn_frame = tk.Frame(root, bg=self.main_bg, padx=35, pady=20)
        btn_frame.pack(fill=tk.X, side=tk.BOTTOM)

        self.install_btn = tk.Button(
            btn_frame, 
            text="BẮT ĐẦU CÀI ĐẶT", 
            command=self.start_install_thread, 
            bg=self.theme_color, 
            fg=self.secondary_bg, 
            activebackground="#E69500",
            activeforeground=self.secondary_bg,
            font=("Segoe UI", 12, "bold"),
            relief="flat",
            cursor="hand2",
            height=2
        )
        self.install_btn.pack(fill=tk.X)
        
        # Initial state check
        self.update_install_btn_state()

    def set_icon(self):
        # List of potential icon paths
        icon_paths = [
            resource_path("icon.png"), # Prioritize icon.png as requested
            resource_path("icon.ico"),
            resource_path(os.path.join("App", "icon.ico")),
            os.path.join(os.path.dirname(os.path.abspath(__file__)), "icon.png"),
            os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "App", "icon.ico"),
            os.path.join(os.getcwd(), "App", "icon.ico"),
            "icon.ico"
        ]
        
        for path in icon_paths:
            if os.path.exists(path):
                try:
                    if path.lower().endswith(".png"):
                        icon_img = tk.PhotoImage(file=path)
                        self.root.iconphoto(True, icon_img)
                        # Keep a reference to prevent garbage collection
                        self.root._icon_img = icon_img # type: ignore
                    else:
                        self.root.iconbitmap(path)
                    return
                except Exception:
                    continue

    def add_logo(self, parent):
        logo_path = resource_path("logo.png")
        if not os.path.exists(logo_path):
            return

        if HAS_PIL:
            try:
                img = Image.open(logo_path)
                # Drastically smaller logo: max width 150, max height 25
                max_w = 150
                max_h = 25
                w, h = img.size
                
                # Calculate ratio to fit both constraints
                ratio = min(max_w / w, max_h / h)
                new_w = int(w * ratio)
                new_h = int(h * ratio)
                
                img = img.resize((new_w, new_h), Image.LANCZOS)
                self.logo_tk = ImageTk.PhotoImage(img) # type: ignore
                tk.Label(parent, image=self.logo_tk, bg=self.main_bg).pack(pady=(0, 5))
            except Exception as e:
                print(f"Error loading logo with PIL: {e}")
        else:
            try:
                # Fallback for simple PhotoImage - Aggressive subsampling
                self.logo_tk = tk.PhotoImage(file=logo_path) # type: ignore
                w = self.logo_tk.width()
                h = self.logo_tk.height()
                
                # Calculate required scale factor
                scale = max(1, w // 150, h // 25)
                if scale > 1:
                    self.logo_tk = self.logo_tk.subsample(scale, scale)
                
                tk.Label(parent, image=self.logo_tk, bg=self.main_bg).pack(pady=(0, 5))
            except Exception as e:
                print(f"Error loading logo with PhotoImage: {e}")




    def log(self, message, type="info"):
        self.log_text.config(state=tk.NORMAL)
        prefix = "> "
        if type == "error": prefix = "ERR: "
        elif type == "success": prefix = "OK: "
        
        self.log_text.insert(tk.END, f"{prefix}{message}\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

    def show_guide(self):
        guide_text = (
            "HƯỚNG DẪN SỬ DỤNG:\n\n"
            "1. Nhập địa chỉ IP của thiết bị FaceID vào ô 'Địa chỉ IP'.\n"
            "2. Nhấn vào ô 'Đường dẫn file APK' để chọn file cần cài đặt.\n"
            "3. Nhấn 'BẮT ĐẦU CÀI ĐẶT' để thực hiện.\n\n"
            "LƯU Ý:\n"
            "- Thiết bị FaceID và máy tính phải cùng mạng nội bộ.\n"
            "- Đảm bảo thiết bị đã Online."
        )
        messagebox.showinfo("Hướng dẫn", guide_text)

    def browse_apk(self):
        filename = filedialog.askopenfilename(filetypes=[("APK files", "*.apk")])
        if filename:
            self.apk_path_var.set(filename)
            self.log(f"Đã chọn file: {os.path.basename(filename)}")
            self.update_install_btn_state()

    def update_install_btn_state(self, *args):
        apk = self.apk_path_var.get().strip()
        if not apk or apk == "Chạm để chọn file APK..." or not apk.lower().endswith(".apk") or not os.path.exists(apk):
            self.install_btn.config(state=tk.DISABLED)
        else:
            self.install_btn.config(state=tk.NORMAL)

    def validate_ip_input(self, p):
        if p == "": return True
        return all(c.isdigit() or c == "." for c in p)

    def is_valid_ip_format(self, ip):
        parts = ip.split(".")
        if len(parts) != 4: return False
        try: return all(0 <= int(part) <= 255 for part in parts)
        except ValueError: return False

    def run_adb(self, args):
        try:
            result = subprocess.run(
                [self.adb_exe] + args,
                capture_output=True,
                text=True,
                creationflags=0x08000000,
                timeout=30
            )
            return result
        except Exception as e:
            self.log(f"Lỗi ADB: {str(e)}", "error")
            return None

    def install_process(self):
        ip = self.ip_entry.get().strip()
        apk = self.apk_path_var.get().strip()

        if apk == "Chạm để chọn file APK...":
            apk = ""

        if not ip or not self.is_valid_ip_format(ip):
            self.log("Định dạng IP không hợp lệ!", "error")
            self.log("TRẠNG THÁI: Cài đặt không thành công", "error")
            self.root.after(0, self.reset_ui)
            return

        if not apk or not os.path.exists(apk):
            self.log("Vui lòng chọn file APK!", "error")
            self.log("TRẠNG THÁI: Cài đặt không thành công", "error")
            self.root.after(0, self.reset_ui)
            return

        # 1. ADB Connect
        self.log(f"Kết nối tới {ip}...")
        res_connect = self.run_adb(["connect", ip])
        if not res_connect or ("connected to" not in res_connect.stdout.lower() and "already connected to" not in res_connect.stdout.lower()):
            self.log("Không thể kết nối tới thiết bị qua ADB!", "error")
            self.log("TRẠNG THÁI: Cài đặt không thành công", "error")
            self.root.after(0, lambda: messagebox.showerror("Lỗi", "Không thể kết nối tới thiết bị!"))
            self.root.after(0, self.reset_ui)
            return
        self.log("Kết nối thành công.", "success")

        # 2. ADB Install
        self.log("Đang cài đặt ứng dụng...")
        res_install = self.run_adb(["-s", ip, "install", "-r", apk])
        if not res_install or "Success" not in res_install.stdout:
            self.log("Lỗi trong quá trình cài đặt!", "error")
            if res_install: self.log(res_install.stdout)
            self.log("TRẠNG THÁI: Cài đặt không thành công", "error")
            self.root.after(0, lambda: messagebox.showerror("Lỗi", "Cài đặt không thành công!"))
            self.root.after(0, self.reset_ui)
            return
        
        self.log("Cài đặt thành công!", "success")
        self.log("TRẠNG THÁI: Cài đặt thành công", "success")

        # 3. ADB Reboot
        self.log("Khởi động lại thiết bị...")
        self.run_adb(["-s", ip, "reboot"])
        
        self.root.after(0, lambda: messagebox.showinfo("Thông báo", "Cài đặt thành công!\nThiết bị đang khởi động lại."))
        self.root.after(0, self.root.quit)

    def reset_ui(self):
        self.install_btn.config(text="BẮT ĐẦU CÀI ĐẶT")
        self.update_install_btn_state()

    def start_install_thread(self):
        self.install_btn.config(state=tk.DISABLED, text="ĐANG XỬ LÝ...")
        threading.Thread(target=self.install_process, daemon=True).start()

if __name__ == "__main__":
    root = tk.Tk()
    app = MiniInstallerApp(root)
    root.mainloop()


