import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
from utils.adb_utils import ADBUtils
from utils.logger import setup_logger

VERSION = "1.0.0"

class DeviceSelector:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title(f"APK Extractor v{VERSION}")
        self.root.geometry("600x500")
        
        self.adb = ADBUtils()
        self.logger = setup_logger()
        
        self.setup_ui()
        
        # Xử lý sự kiện đóng cửa sổ
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
    def setup_ui(self):
        # Frame kết nối IP
        ip_frame = ttk.LabelFrame(self.root, text="Kết nối thiết bị", padding=10)
        ip_frame.pack(fill="x", padx=10, pady=5)
        
        # IP Address
        ttk.Label(ip_frame, text="IP:").pack(side="left", padx=5)
        self.ip_var = tk.StringVar()
        ip_entry = ttk.Entry(ip_frame, textvariable=self.ip_var, width=15)
        ip_entry.pack(side="left", padx=5)
        
        # Port
        ttk.Label(ip_frame, text="Port:").pack(side="left", padx=5)
        self.port_var = tk.StringVar(value="5555")
        port_entry = ttk.Entry(ip_frame, textvariable=self.port_var, width=6)
        port_entry.pack(side="left", padx=5)
        
        # Nút kết nối
        connect_btn = ttk.Button(ip_frame, text="Kết nối", command=self.connect_device)
        connect_btn.pack(side="left", padx=5)
        
        # Frame chọn thiết bị
        device_frame = ttk.LabelFrame(self.root, text="Chọn thiết bị", padding=10)
        device_frame.pack(fill="x", padx=10, pady=5)
        
        self.device_combo = ttk.Combobox(device_frame, state="readonly")
        self.device_combo.pack(side="left", fill="x", expand=True)
        
        refresh_btn = ttk.Button(device_frame, text="Làm mới", command=self.refresh_devices)
        refresh_btn.pack(side="right", padx=5)
        
        # Frame chọn package
        package_frame = ttk.LabelFrame(self.root, text="Chọn ứng dụng", padding=10)
        package_frame.pack(fill="x", padx=10, pady=5)
        
        self.package_combo = ttk.Combobox(package_frame, state="readonly")
        self.package_combo.pack(side="left", fill="x", expand=True)
        
        refresh_pkg_btn = ttk.Button(package_frame, text="Làm mới", command=self.refresh_packages)
        refresh_pkg_btn.pack(side="right", padx=5)
        
        # Frame chọn đường dẫn lưu
        path_frame = ttk.LabelFrame(self.root, text="Chọn nơi lưu", padding=10)
        path_frame.pack(fill="x", padx=10, pady=5)
        
        self.path_var = tk.StringVar()
        path_entry = ttk.Entry(path_frame, textvariable=self.path_var)
        path_entry.pack(side="left", fill="x", expand=True)
        
        browse_btn = ttk.Button(path_frame, text="Duyệt", command=self.browse_path)
        browse_btn.pack(side="right", padx=5)
        
        # Nút trích xuất
        extract_btn = ttk.Button(self.root, text="Trích xuất", command=self.extract_apk)
        extract_btn.pack(pady=20)
        
        # Vô hiệu hóa các control cho đến khi kết nối thành công
        self.set_controls_state(tk.DISABLED)
        
    def set_controls_state(self, state):
        """Vô hiệu hóa/kích hoạt các control"""
        self.device_combo.configure(state=state)
        self.package_combo.configure(state=state)
        self.path_var.set("")
        
    def connect_device(self):
        """Kết nối đến thiết bị qua IP"""
        ip = self.ip_var.get().strip()
        try:
            port = int(self.port_var.get())
        except ValueError:
            messagebox.showerror("Lỗi", "Port không hợp lệ!")
            return
            
        if not ip:
            messagebox.showerror("Lỗi", "Vui lòng nhập địa chỉ IP!")
            return
            
        # Vô hiệu hóa các control trong quá trình kết nối
        self.set_controls_state(tk.DISABLED)
        
        if self.adb.connect_device(ip, port):
            # Kết nối thành công, làm mới danh sách thiết bị
            self.refresh_devices()
            # Kích hoạt các control
            self.set_controls_state("readonly")
            messagebox.showinfo("Thành công", f"Đã kết nối thành công đến {ip}:{port}")
        else:
            messagebox.showerror("Lỗi", "Không thể kết nối đến thiết bị!")
            
    def on_closing(self):
        """Xử lý sự kiện đóng cửa sổ"""
        if messagebox.askokcancel("Thoát", "Bạn có muốn thoát không?"):
            self.adb.disconnect_all()  # Ngắt kết nối tất cả thiết bị
            self.root.destroy()
        
    def refresh_devices(self):
        """Làm mới danh sách thiết bị"""
        devices = self.adb.get_connected_devices()
        if devices:
            self.device_combo['values'] = devices
            self.device_combo.set(devices[0])
            self.refresh_packages()
        else:
            messagebox.showwarning("Cảnh báo", "Không tìm thấy thiết bị nào được kết nối!")
            self.set_controls_state(tk.DISABLED)
            
    def refresh_packages(self):
        """Làm mới danh sách package"""
        device = self.device_combo.get()
        if device:
            packages = self.adb.get_installed_packages(device)
            if packages:
                self.package_combo['values'] = sorted(packages)
                self.package_combo.set(packages[0])
            else:
                messagebox.showwarning("Cảnh báo", "Không tìm thấy package nào!")
                
    def browse_path(self):
        """Chọn đường dẫn lưu file"""
        path = filedialog.askdirectory()
        if path:
            self.path_var.set(path)
            
    def extract_apk(self):
        """Trích xuất APK từ thiết bị"""
        device = self.device_combo.get()
        package = self.package_combo.get()
        save_path = self.path_var.get()
        
        if not all([device, package, save_path]):
            messagebox.showerror("Lỗi", "Vui lòng chọn đầy đủ thiết bị, package và đường dẫn lưu!")
            return
            
        # Lấy đường dẫn package trên thiết bị
        package_path = self.adb.get_package_path(device, package)
        if not package_path:
            messagebox.showerror("Lỗi", "Không thể lấy đường dẫn package!")
            return
            
        # Tạo tên file output
        output_file = os.path.join(save_path, f"{package}.apk")
        
        # Kéo file APK về
        if self.adb.pull_apk(device, package_path, output_file):
            messagebox.showinfo("Thành công", f"Đã trích xuất APK thành công!\nLưu tại: {output_file}")
        else:
            messagebox.showerror("Lỗi", "Không thể trích xuất APK!")
            
    def run(self):
        """Chạy giao diện"""
        self.root.mainloop() 