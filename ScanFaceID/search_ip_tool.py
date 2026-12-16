import tkinter as tk
from tkinter import ttk, scrolledtext
import threading
import subprocess
import ipaddress
import time
import sys
from datetime import datetime

VERSION = "1.0.0"

class SearchIPTool:
    def __init__(self, root):
        self.root = root
        self.root.title(f"Search IP Tool v{VERSION}")
        self.root.geometry("800x600")
        self.root.configure(bg='#2b2b2b')

        # Variables
        self.is_scanning = False
        self.current_ip = None
        self.connected_ip = None
        self.scan_thread = None
        self.stop_scan = False

        # Find ADB and scrcpy paths
        self.adb_path = self.find_adb()
        self.scrcpy_path = None  # Will be found when needed

        # Bind window close event
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        self.setup_ui()

    def setup_ui(self):
        # Main frame
        main_frame = tk.Frame(self.root, bg='#2b2b2b')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Title
        title_label = tk.Label(
            main_frame,
            text="SEARCH IP TOOL",
            font=("Arial", 24, "bold"),
            fg='#ffffff',
            bg='#2b2b2b'
        )
        title_label.pack(pady=(0, 30))

        # Input frame
        input_frame = tk.Frame(main_frame, bg='#2b2b2b')
        input_frame.pack(fill=tk.X, pady=(0, 20))

        # IP Range input
        ip_label = tk.Label(
            input_frame,
            text="Nhập dải IP:",
            font=("Arial", 12, "bold"),
            fg='#ffffff',
            bg='#2b2b2b'
        )
        ip_label.pack(anchor=tk.W, pady=(0, 5))

        self.ip_entry = tk.Entry(
            input_frame,
            font=("Arial", 12),
            bg='#3c3c3c',
            fg='#ffffff',
            insertbackground='#ffffff',
            relief=tk.FLAT,
            bd=0
        )
        self.ip_entry.pack(fill=tk.X, pady=(0, 20))

        # Bind Enter key to start scan
        self.ip_entry.bind('<Return>', lambda event: self.start_scan())

        # Bind key validation
        self.ip_entry.bind('<KeyPress>', self.validate_ip_input)

        # Buttons frame
        button_frame = tk.Frame(main_frame, bg='#2b2b2b')
        button_frame.pack(fill=tk.X, pady=(0, 20))

        # Scan button
        self.scan_button = tk.Button(
            button_frame,
            text="Scan",
            font=("Arial", 12, "bold"),
            bg='#4CAF50',
            fg='#ffffff',
            relief=tk.FLAT,
            bd=0,
            command=self.start_scan,
            cursor='hand2'
        )
        self.scan_button.pack(side=tk.LEFT, padx=(0, 10))

        # Continue button
        self.continue_button = tk.Button(
            button_frame,
            text="Continue",
            font=("Arial", 12, "bold"),
            bg='#FF9800',
            fg='#ffffff',
            relief=tk.FLAT,
            bd=0,
            command=self.continue_scanning,
            cursor='hand2',
            state=tk.DISABLED
        )
        self.continue_button.pack(side=tk.LEFT, padx=(0, 10))

        # Stop button
        self.stop_button = tk.Button(
            button_frame,
            text="Stop",
            font=("Arial", 12, "bold"),
            bg='#f44336',
            fg='#ffffff',
            relief=tk.FLAT,
            bd=0,
            command=self.stop_scanning,
            cursor='hand2',
            state=tk.DISABLED
        )
        self.stop_button.pack(side=tk.LEFT, padx=(0, 10))

        # View screen button
        self.view_screen_button = tk.Button(
            button_frame,
            text="Remote",
            font=("Arial", 12, "bold"),
            bg='#2196F3',
            fg='#ffffff',
            relief=tk.FLAT,
            bd=0,
            command=self.view_screen,
            cursor='hand2',
            state=tk.DISABLED
        )
        self.view_screen_button.pack(side=tk.LEFT)

        # Status frame
        status_frame = tk.Frame(main_frame, bg='#2b2b2b')
        status_frame.pack(fill=tk.X, pady=(0, 20))

        # Current IP label
        self.current_ip_label = tk.Label(
            status_frame,
            text="IP hiện tại: Chưa bắt đầu",
            font=("Arial", 10, "bold"),
            fg='#ffffff',
            bg='#2b2b2b'
        )
        self.current_ip_label.pack(anchor=tk.W)

        # Connected IP label
        self.connected_ip_label = tk.Label(
            status_frame,
            text="IP đã kết nối: Chưa có",
            font=("Arial", 10, "bold"),
            fg='#00ff00',
            bg='#2b2b2b'
        )
        self.connected_ip_label.pack(anchor=tk.W)

        # Log frame
        log_frame = tk.Frame(main_frame, bg='#2b2b2b')
        log_frame.pack(fill=tk.BOTH, expand=True)

        log_label = tk.Label(
            log_frame,
            text="LOG:",
            font=("Arial", 12, "bold"),
            fg='#ffffff',
            bg='#2b2b2b'
        )
        log_label.pack(anchor=tk.W, pady=(0, 5))

        # Log text area
        self.log_text = scrolledtext.ScrolledText(
            log_frame,
            font=("Consolas", 10),
            bg='#1e1e1e',
            fg='#ffffff',
            insertbackground='#ffffff',
            relief=tk.FLAT,
            bd=0,
            wrap=tk.WORD
        )
        self.log_text.pack(fill=tk.BOTH, expand=True)

        # Configure text tags for different log levels
        self.log_text.tag_configure("info", foreground="#ffffff")
        self.log_text.tag_configure("success", foreground="#00ff00")
        self.log_text.tag_configure("error", foreground="#ff0000")
        self.log_text.tag_configure("warning", foreground="#ffff00")

    def find_adb(self):
        """Find ADB executable in various locations"""
        import os
        import shutil

        # Get script directory
        script_dir = os.path.dirname(os.path.abspath(__file__))

        # Check if running from exe (PyInstaller)
        if getattr(sys, 'frozen', False):
            base_path = sys._MEIPASS
            # Check in exe directory
            exe_adb = os.path.join(base_path, "adb.exe")
            if os.path.exists(exe_adb):
                return exe_adb
            # Check in scrcpy folder in exe
            exe_scrcpy_adb = os.path.join(base_path, "scrcpy", "adb.exe")
            if os.path.exists(exe_scrcpy_adb):
                return exe_scrcpy_adb

        # Check script directory
        script_adb = os.path.join(script_dir, "adb.exe")
        if os.path.exists(script_adb):
            return script_adb

        # Check scrcpy folder in script directory
        script_scrcpy_adb = os.path.join(script_dir, "scrcpy", "adb.exe")
        if os.path.exists(script_scrcpy_adb):
            return script_scrcpy_adb

        # Check current working directory
        current_dir_adb = os.path.join(os.getcwd(), "adb.exe")
        if os.path.exists(current_dir_adb):
            return current_dir_adb

        # Check scrcpy folder in current directory
        current_scrcpy_adb = os.path.join(os.getcwd(), "scrcpy", "adb.exe")
        if os.path.exists(current_scrcpy_adb):
            return current_scrcpy_adb

        # Check if adb is in PATH
        try:
            adb_in_path = shutil.which("adb")
            if adb_in_path:
                return adb_in_path
        except:
            pass

        # Return None if not found
        return None

    def validate_ip_input(self, event):
        """Validate IP input to allow only 3 numbers with dots"""
        # Allow control keys
        if event.keysym in ['BackSpace', 'Delete', 'Tab', 'Return', 'Left', 'Right', 'Home', 'End']:
            return

        # Get current text
        current_text = self.ip_entry.get()

        # Allow only digits and dots
        if event.char.isdigit() or event.char == '.':
            # Check if adding this character would exceed 3 parts
            if event.char == '.':
                parts = current_text.split('.')
                if len(parts) >= 3:
                    return 'break'
            return

        # Block all other characters
        return 'break'

    def log(self, message, level="info"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}\n"
        self.log_text.insert(tk.END, log_message, level)
        self.log_text.see(tk.END)
        self.root.update_idletasks()

    def generate_ip_range(self, ip_base):
        """Generate IP range from base IP"""
        try:
            # Parse the base IP
            if not ip_base.endswith('.'):
                ip_base += '.'

            # Generate range from .2 to .255
            start_ip = ip_base + "2"
            end_ip = ip_base + "255"

            start = ipaddress.IPv4Address(start_ip)
            end = ipaddress.IPv4Address(end_ip)

            return [str(ipaddress.IPv4Address(ip)) for ip in range(int(start), int(end) + 1)]
        except Exception as e:
            self.log(f"Lỗi khi tạo dải IP: {e}", "error")
            return []

    def ping_ip(self, ip):
        """Ping an IP address twice"""
        try:
            for attempt in range(2):
                result = subprocess.run(
                    ['ping', '-n', '1', '-w', '1000', ip],
                    capture_output=True,
                    text=True,
                    timeout=0.5,
                    creationflags=subprocess.CREATE_NO_WINDOW
                )
                if result.returncode == 0:
                    return True
            return False
        except Exception as e:
            return False

    def adb_connect(self, ip):
        """Try to connect via ADB with 2 second timeout"""
        try:
            # Use found ADB path or default to 'adb'
            adb_cmd = self.adb_path if self.adb_path else 'adb'

            result = subprocess.run(
                [adb_cmd, 'connect', f'{ip}:5555'],
                capture_output=True,
                text=True,
                timeout=0.5,
                creationflags=subprocess.CREATE_NO_WINDOW
            )

            if result.returncode == 0 and "connected" in result.stdout.lower():
                return True
            return False
        except subprocess.TimeoutExpired:
            self.log(f"ADB connect timeout cho {ip}", "warning")
            return False
        except Exception as e:
            self.log(f"Lỗi ADB connect {ip}: {e}", "error")
            return False

    def scan_ips(self):
        """Main scanning function"""
        ip_base = self.ip_entry.get().strip()
        if not ip_base:
            self.log("Vui lòng nhập dải IP", "error")
            return

        ip_list = self.generate_ip_range(ip_base)
        if not ip_list:
            return

        self.log(f"Bắt đầu quét {len(ip_list)} IP từ {ip_list[0]} đến {ip_list[-1]}", "info")

        for ip in ip_list:
            if self.stop_scan:
                self.log("Quét đã bị dừng", "warning")
                break

            self.current_ip = ip
            self.current_ip_label.config(text=f"IP hiện tại: {ip}")
            self.root.update_idletasks()

            self.log(f"Đang ping {ip}...", "info")

            if self.ping_ip(ip):
                self.log(f"✓ Ping thành công {ip}", "success")

                self.log(f"Đang thử ADB connect {ip}...", "info")
                if self.adb_connect(ip):
                    self.log(f"✓ ADB connect thành công {ip}", "success")
                    self.connected_ip = ip
                    self.connected_ip_label.config(text=f"IP đã kết nối: {ip}")
                    self.view_screen_button.config(state=tk.NORMAL)
                    self.is_scanning = False
                    self.stop_scan = True
                    self.scan_button.config(state=tk.NORMAL)
                    self.continue_button.config(state=tk.NORMAL)
                    self.stop_button.config(state=tk.DISABLED)
                    self.current_ip_label.config(text="IP hiện tại: Đã tìm thấy")
                    return
                else:
                    self.log(f"✗ ADB connect thất bại {ip}", "error")
            else:
                self.log(f"✗ Ping thất bại {ip}", "error")

        self.log("Hoàn thành quét tất cả IP", "info")
        self.stop_scanning()

    def continue_scan(self):
        """Continue scanning from current IP"""
        ip_base = self.ip_entry.get().strip()
        if not ip_base:
            self.log("Vui lòng nhập dải IP", "error")
            return

        ip_list = self.generate_ip_range(ip_base)
        if not ip_list:
            return

        # Find current IP index
        current_index = 0
        if self.current_ip:
            try:
                current_index = ip_list.index(self.current_ip)
                # Start from next IP
                current_index += 1
                self.log(f"Tiếp tục quét từ IP {ip_list[current_index]} (thứ {current_index + 1}/{len(ip_list)})", "info")
            except (ValueError, IndexError):
                current_index = 0
                self.log(f"Không tìm thấy IP hiện tại, bắt đầu từ đầu: {ip_list[0]}", "warning")
        else:
            self.log(f"Không có IP hiện tại, bắt đầu từ đầu: {ip_list[0]}", "warning")

        # Continue scanning from current index
        for i in range(current_index, len(ip_list)):
            ip = ip_list[i]
            if self.stop_scan:
                self.log("Quét đã bị dừng", "warning")
                break

            self.current_ip = ip
            self.current_ip_label.config(text=f"IP hiện tại: {ip}")
            self.root.update_idletasks()

            self.log(f"Đang ping {ip}...", "info")

            if self.ping_ip(ip):
                self.log(f"✓ Ping thành công {ip}", "success")

                self.log(f"Đang thử ADB connect {ip}...", "info")
                if self.adb_connect(ip):
                    self.log(f"✓ ADB connect thành công {ip}", "success")
                    self.connected_ip = ip
                    self.connected_ip_label.config(text=f"IP đã kết nối: {ip}")
                    self.view_screen_button.config(state=tk.NORMAL)
                    self.is_scanning = False
                    self.stop_scan = True
                    self.scan_button.config(state=tk.NORMAL)
                    self.continue_button.config(state=tk.NORMAL)
                    self.stop_button.config(state=tk.DISABLED)
                    self.current_ip_label.config(text="IP hiện tại: Đã tìm thấy")
                    return
                else:
                    self.log(f"✗ ADB connect thất bại {ip}", "error")
            else:
                self.log(f"✗ Ping thất bại {ip}", "error")

        self.log("Hoàn thành quét tất cả IP", "info")
        self.stop_scanning()

    def start_scan(self):
        """Start the scanning process"""
        # Start new scan
        self.is_scanning = True
        self.stop_scan = False
        self.connected_ip = None
        self.current_ip = None
        self.connected_ip_label.config(text="IP đã kết nối: Chưa có")
        self.view_screen_button.config(state=tk.DISABLED)
        self.scan_button.config(state=tk.DISABLED)
        self.continue_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)

        # Don't clear log - keep all history
        # self.log_text.delete(1.0, tk.END)

        # Start scanning in separate thread
        self.scan_thread = threading.Thread(target=self.scan_ips, daemon=True)
        self.scan_thread.start()

    def continue_scanning(self):
        """Continue scanning from where it stopped"""
        self.is_scanning = True
        self.stop_scan = False
        self.scan_button.config(state=tk.DISABLED)
        self.continue_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.log("Tiếp tục quét từ IP hiện tại...", "info")

        # Continue scanning in separate thread
        self.scan_thread = threading.Thread(target=self.continue_scan, daemon=True)
        self.scan_thread.start()

    def view_screen(self):
        """Open scrcpy to view device screen"""
        if not self.connected_ip:
            self.log("Chưa có IP được kết nối", "error")
            return

        try:
            import os
            import shutil

            # Try to find scrcpy in multiple locations
            scrcpy_path = None

            # Get script directory
            script_dir = os.path.dirname(os.path.abspath(__file__))

            # Check if running from exe (PyInstaller)
            if getattr(sys, 'frozen', False):
                # Running from exe
                base_path = sys._MEIPASS
                exe_scrcpy = os.path.join(base_path, "scrcpy.exe")
                if os.path.exists(exe_scrcpy):
                    scrcpy_path = exe_scrcpy

                # Check scrcpy folder in exe
                if not scrcpy_path:
                    exe_scrcpy_folder = os.path.join(base_path, "scrcpy", "scrcpy.exe")
                    if os.path.exists(exe_scrcpy_folder):
                        scrcpy_path = exe_scrcpy_folder

            # Check script directory first (most common case)
            if not scrcpy_path:
                script_scrcpy_folder = os.path.join(script_dir, "scrcpy", "scrcpy.exe")
                if os.path.exists(script_scrcpy_folder):
                    scrcpy_path = script_scrcpy_folder

            # Check script directory root
            if not scrcpy_path:
                script_dir_scrcpy = os.path.join(script_dir, "scrcpy.exe")
                if os.path.exists(script_dir_scrcpy):
                    scrcpy_path = script_dir_scrcpy

            # Check current directory
            if not scrcpy_path:
                current_dir_scrcpy = os.path.join(os.getcwd(), "scrcpy.exe")
                if os.path.exists(current_dir_scrcpy):
                    scrcpy_path = current_dir_scrcpy

            # Check scrcpy subfolder in current directory
            if not scrcpy_path:
                scrcpy_folder = os.path.join(os.getcwd(), "scrcpy", "scrcpy.exe")
                if os.path.exists(scrcpy_folder):
                    scrcpy_path = scrcpy_folder

            # Check if scrcpy is in PATH
            if not scrcpy_path:
                try:
                    scrcpy_path = shutil.which("scrcpy")
                except:
                    pass

            if not scrcpy_path or not os.path.exists(scrcpy_path):
                self.log("Không tìm thấy scrcpy.exe. Vui lòng đặt scrcpy.exe trong cùng thư mục với tool hoặc thêm vào PATH", "error")
                return

            self.log(f"Tìm thấy scrcpy tại: {scrcpy_path}", "info")

            # Prepare environment for scrcpy
            env = os.environ.copy()

            # If ADB is found, set ADB path in environment so scrcpy can use it
            if self.adb_path:
                # Get directory containing adb.exe
                adb_dir = os.path.dirname(self.adb_path)
                # Add to PATH so scrcpy can find adb
                if 'PATH' in env:
                    env['PATH'] = adb_dir + os.pathsep + env['PATH']
                else:
                    env['PATH'] = adb_dir
                self.log(f"Sử dụng ADB tại: {self.adb_path}", "info")
            else:
                self.log("Cảnh báo: Không tìm thấy ADB, scrcpy có thể không hoạt động", "warning")

            # Start scrcpy in background with proper environment
            subprocess.Popen([
                scrcpy_path,
                "--serial", f"{self.connected_ip}:5555"
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
               creationflags=subprocess.CREATE_NO_WINDOW, env=env)

            self.log(f"Đã mở scrcpy cho {self.connected_ip}", "success")

        except Exception as e:
            self.log(f"Lỗi khi mở scrcpy: {e}", "error")

    def adb_disconnect_all(self):
        """Disconnect all ADB connections"""
        try:
            # Use found ADB path or default to 'adb'
            adb_cmd = self.adb_path if self.adb_path else 'adb'

            result = subprocess.run(
                [adb_cmd, 'disconnect'],
                capture_output=True,
                text=True,
                timeout=0.5,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            if result.returncode == 0:
                self.log("Đã disconnect tất cả ADB", "info")
            else:
                self.log("Lỗi khi disconnect ADB", "error")
        except Exception as e:
            self.log(f"Lỗi disconnect ADB: {e}", "error")

    def stop_scanning(self):
        """Stop the scanning process"""
        self.is_scanning = False
        self.stop_scan = True

        # Don't disconnect ADB when stopping, only when closing the app
        # self.adb_disconnect_all()

        self.scan_button.config(state=tk.NORMAL)
        self.continue_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.current_ip_label.config(text="IP hiện tại: Đã dừng")

    def on_closing(self):
        """Handle window closing event"""
        if self.is_scanning:
            self.stop_scanning()

        # Always disconnect ADB when closing
        self.adb_disconnect_all()

        # Destroy the window
        self.root.destroy()

def main():
    root = tk.Tk()
    app = SearchIPTool(root)
    root.mainloop()

if __name__ == "__main__":
    main()
