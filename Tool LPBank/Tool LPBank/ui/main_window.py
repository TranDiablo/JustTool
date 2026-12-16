import tkinter as tk
from tkinter import filedialog
from ui.styles import AppStyles
from ui.left_panel import LeftPanel
from ui.middle_panel import MiddlePanel
from ui.right_panel import RightPanel
from ui.dialogs import show_guide_window, ask_package_and_version
from core.adb_manager import ADBManager
from core.device_manager import DeviceManager
from core.apk_handler import APKHandler
from core.ui_state_manager import UIStateManager
from threads.connection_thread import ConnectionThread
from threads.ping_thread import PingMonitorThread
from threads.batch_operations import BatchInstallThread, BatchLaunchThread, BatchRebootThread
from config import COLORS, APP_CONFIG, PATHS
import threading
import os

class MainWindow:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_CONFIG["title"])
        self.root.geometry(APP_CONFIG["geometry"])
        
        # Managers
        self.adb_manager = ADBManager()
        self.device_manager = DeviceManager(self.adb_manager)
        self.apk_handler = APKHandler(self.adb_manager)
        
        # State
        self.active_thread = None
        self.stop_event = threading.Event()
        
        self.setup_ui()
        
        # Initialize UI State Manager after UI is setup
        all_widgets = {}
        all_widgets.update(self.left_panel.get_widgets())
        all_widgets.update(self.middle_panel.get_widgets())
        self.ui_manager = UIStateManager(all_widgets)
        
        # Trace APK path changes
        self.left_panel.apk_path.trace_add("write", self.on_apk_path_changed)
        # Initial check
        self.on_apk_path_changed()

    def setup_ui(self):
        AppStyles.apply_theme(self.root)
        
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1, minsize=APP_CONFIG["min_width_left"])
        self.root.grid_columnconfigure(1, weight=1, minsize=APP_CONFIG["min_width_middle"])
        self.root.grid_columnconfigure(2, weight=1, minsize=APP_CONFIG["min_width_right"])

        # Panels
        self.left_panel = LeftPanel(self.root, self.device_manager, {
            "on_add": self.add_ip,
            "on_delete": self.delete_ips,
            "on_import": self.import_ips,
            "on_browse_apk": self.browse_apk,
            "on_reboot_all": self.batch_reboot,
            "on_install_all": self.batch_install,
            "on_ping_all": self.batch_ping,
            "on_launch_all": self.batch_launch
        })
        self.left_panel.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

        self.middle_panel = MiddlePanel(self.root, {
            "on_connect": self.toggle_connect,
            "on_install": self.install_apk,
            "on_view_screen": self.view_screen,
            "on_open_app": self.open_app,
            "on_reboot": self.reboot_device,
            "on_get_pin": self.get_pin,
            "on_clear_log": self.clear_log,
            "on_show_guide": self.show_guide
        })
        self.middle_panel.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)

        self.right_panel = RightPanel(self.root, {})
        self.right_panel.grid(row=0, column=2, sticky="nsew", padx=5, pady=5)

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    # --- Callbacks ---
    def log(self, message):
        self.middle_panel.append_log(message)

    def add_ip(self, ip):
        ip = ip.strip()
        if not ip: return
        if self.device_manager.add_ip(ip):
            self.log(f"Đã thêm IP: {ip}")
            self.left_panel.update_listbox(self.device_manager.get_ip_list())
        else:
            self.log(f"IP không hợp lệ hoặc đã tồn tại: {ip}")

    def delete_ips(self, ips=None, all_ips=False):
        if all_ips:
            self.device_manager.clear_list()
            self.log("Đã xóa toàn bộ IP.")
        elif ips:
            for ip in ips:
                self.device_manager.remove_ip(ip)
                self.log(f"Đã xóa IP: {ip}")
        self.left_panel.update_listbox(self.device_manager.get_ip_list())

    def import_ips(self):
        file_path = filedialog.askopenfilename(filetypes=[("Excel/CSV/TXT files", "*.xlsx;*.txt")])
        if file_path:
            success, added, errors = self.device_manager.import_from_file(file_path)
            if success:
                self.log(f"Đã nhập {len(added)} IP từ file.")
                for err in errors: self.log(err)
                self.left_panel.update_listbox(self.device_manager.get_ip_list())
            else:
                for err in errors: self.log(err)

    def browse_apk(self):
        file_path = filedialog.askopenfilename(filetypes=[("APK files", "*.apk")])
        if file_path:
            self.left_panel.set_apk_path(file_path)
            self.log(f"Đã chọn APK: {file_path}")

    def on_apk_path_changed(self, *args):
        apk = self.left_panel.get_apk_path().strip()
        is_valid = bool(apk and apk.lower().endswith(".apk") and os.path.exists(apk))
        self.ui_manager.set_apk_valid(is_valid)

    def toggle_connect(self, ip=None):
        # Nếu đang ping hàng loạt, luôn ngắt kết nối tất cả
        if self.ui_manager.pinging_all:
            self.adb_manager.disconnect_all_devices()
            self.device_manager.set_connected_ip(None)
            self.ui_manager.set_connected_ip(None)
            self.middle_panel.update_connect_btn(False)
            self.right_panel.update_pin("----")
            self.log("Đã ngắt kết nối tất cả.")
            return
        
        # Kiểm tra kết nối ADB thực tế thay vì chỉ dựa vào state
        connected_ip = self.device_manager.get_connected_ip()
        if connected_ip and self.adb_manager.is_device_connected(connected_ip):
            self.adb_manager.disconnect_device()
            self.device_manager.set_connected_ip(None)
            self.ui_manager.set_connected_ip(None)
            self.middle_panel.update_connect_btn(False)
            self.right_panel.update_pin("----")
            self.log("Đã ngắt kết nối.")
        else:
            target_ip = ip or (self.left_panel.get_selected_ips()[0] if self.left_panel.get_selected_ips() else None)
            if not target_ip:
                self.log("Vui lòng chọn IP để kết nối.")
                return
            
            # Disconnect all before connecting to prevent stuck state
            self.adb_manager.disconnect_device()
            
            self.log(f"\n--- FACEID IP: {target_ip} ---")
            self.log(" Ping:")
            
            # Khóa nút ngay lập tức
            self.ui_manager.set_connecting(True)
            
            # Thực hiện ping trước khi kết nối (chạy trong thread để không treo UI)
            threading.Thread(target=self._connection_flow_task, args=(target_ip,), daemon=True).start()

    def _connection_flow_task(self, ip):
        # 1. Ping
        success, details = self.device_manager.ping_device(ip)
        for line in details:
            self.log(line)
        
        if success:
            self.log("Thiết bị ping OK")
            self.log(" Kết nối tới FaceID...")
            
            # 2. Connect
            connect_success, msg = self.adb_manager.connect_device(ip)
            if connect_success:
                self.root.after(0, lambda: self.on_connect_success(ip, msg))
            else:
                self.root.after(0, lambda: self.on_connect_fail(ip, msg))
        else:
            self.log("Thiết bị ping FAIL")
            self.root.after(0, lambda: self.on_connect_fail(ip, "Ping failed"))

    def on_connect_success(self, ip, msg):
        self.device_manager.set_connected_ip(ip)
        self.ui_manager.set_connected_ip(ip)
        self.ui_manager.set_connecting(False)
        self.root.after(0, lambda: self.middle_panel.update_connect_btn(True))
        self.log("Thiết bị Online")
        self.get_pin()
        self.view_screen()

    def on_connect_fail(self, ip, msg):
        self.ui_manager.set_connecting(False)
        self.log(f"Lỗi kết nối tới {ip}: {msg}")

    def install_apk(self):
        ip = self.device_manager.get_connected_ip()
        apk = self.left_panel.get_apk_path()
        if not ip: 
            self.log("Chưa kết nối thiết bị.")
            return
        if not apk:
            self.log("Chưa chọn file APK.")
            return
        
        self.log("Đang cài đặt...")
        threading.Thread(target=self._install_task, args=(ip, apk), daemon=True).start()

    def _install_task(self, ip, apk):
        success, msg = self.apk_handler.install_apk(ip, apk, stop_event=None)
        self.log(msg)

    def view_screen(self):
        ip = self.device_manager.get_connected_ip()
        if ip:
            self.adb_manager.open_scrcpy(ip)
            self.log("Đang mở màn hình...")
        else:
            self.log("Chưa kết nối thiết bị.")

    def open_app(self):
        # Ưu tiên current_ping_ip khi đang ping hàng loạt
        ip = self.device_manager.get_current_ping_ip() if self.ui_manager.pinging_all else self.device_manager.get_connected_ip()
        if not ip: return
        pkg, _ = ask_package_and_version(self.root, "Bật App", show_version=False)
        if pkg is None: return
        if pkg:
            if self.adb_manager.launch_app(ip, pkg):
                self.log(f"Đã bật app: {pkg}")
            else:
                self.log(f"Lỗi khi bật app: {pkg}")

    def reboot_device(self):
        # Ưu tiên current_ping_ip khi đang ping hàng loạt
        ip = self.device_manager.get_current_ping_ip() if self.ui_manager.pinging_all else self.device_manager.get_connected_ip()
        if ip:
            self.adb_manager.reboot_device(ip)
            self.log(f"Đã gửi lệnh reboot tới {ip}")

    def get_pin(self):
        # Ưu tiên current_ping_ip khi đang ping hàng loạt
        ip = self.device_manager.get_current_ping_ip() if self.ui_manager.pinging_all else self.device_manager.get_connected_ip()
        if ip:
            self.right_panel.update_pin("....")
            threading.Thread(target=self._get_pin_task, args=(ip,), daemon=True).start()

    def _get_pin_task(self, ip):
        pin = self.adb_manager.get_device_pin(ip)
        if pin:
            self.root.after(0, lambda: self.right_panel.update_pin(pin))
            self.log(f"Đã lấy được PIN: {pin}")
        else:
            self.root.after(0, lambda: self.right_panel.update_pin("Err"))
            self.log("Lỗi khi lấy PIN.")

    def clear_log(self):
        self.middle_panel.clear_log()

    def show_guide(self):
        show_guide_window(self.root)

    # --- Batch Operations ---
    def update_ui_state(self, running, active_type=None):
        """Đồng bộ trạng thái UI qua UIStateManager"""
        if active_type:
            self.ui_manager.set_batch_state(active_type, running)
        else:
            self.ui_manager.update_ui_state()

    def stop_batch(self):
        self.stop_event.set()
        self.log("Yêu cầu dừng tiến trình hàng loạt...")

    def batch_finished(self):
        self.active_thread = None
        self.stop_event.clear()
        
        # Reset all batch flags via set_batch_state to ensure proper UI reset
        self.ui_manager.set_batch_state('reboot', False)
        self.ui_manager.set_batch_state('install', False)
        self.ui_manager.set_batch_state('ping', False)
        self.ui_manager.set_batch_state('launch', False)

    def batch_ping(self):
        if self.active_thread: 
            self.stop_batch()
            return
        
        ips = self.device_manager.get_ip_list()
        if not ips:
            self.log("Danh sách IP trống.")
            return
        
        # Reset connected state to prevent stuck button
        self.ui_manager.set_connected_ip(None)
        self.device_manager.set_connected_ip(None)
        
        self.stop_event.clear()
        self.update_ui_state(True, "ping")
        self.active_thread = PingMonitorThread(self.device_manager, ips, self.log, self.batch_finished, self.stop_event, self.ui_manager.set_connected_ip)
        self.active_thread.start()

    def batch_install(self):
        if self.active_thread:
            self.stop_batch()
            return
            
        ips = self.device_manager.get_ip_list()
        if not ips:
            self.log("Danh sách IP trống.")
            return

        apk = self.left_panel.get_apk_path()
        if not apk:
            self.log("Vui lòng chọn file APK trước khi cài đặt hàng loạt.")
            return
        
        import os
        if not os.path.exists(apk):
            self.log(f"File APK không tồn tại: {apk}")
            return
        
        pkg, ver = ask_package_and_version(self.root, "Cài đặt hàng loạt", show_version=True)
        if pkg is None: return
        
        if (pkg and not ver) or (not pkg and ver):
            self.log("Vui lòng nhập cả Package và Version hoặc bỏ trống cả hai.")
            return
            
        # Reset connected state to prevent stuck button
        self.ui_manager.set_connected_ip(None)
        self.device_manager.set_connected_ip(None)
            
        self.stop_event.clear()
        self.update_ui_state(True, "install")
        self.active_thread = BatchInstallThread(self.adb_manager, self.apk_handler, ips, apk, pkg, ver, self.log, self.batch_finished, self.stop_event)
        self.active_thread.start()

    def batch_launch(self):
        if self.active_thread:
            self.stop_batch()
            return
            
        ips = self.device_manager.get_ip_list()
        if not ips:
            self.log("Danh sách IP trống.")
            return
        
        pkg, _ = ask_package_and_version(self.root, "Bật App hàng loạt", show_version=False)
        if pkg is None: return
        if not pkg: return
        
        # Reset connected state to prevent stuck button
        self.ui_manager.set_connected_ip(None)
        self.device_manager.set_connected_ip(None)
        
        self.stop_event.clear()
        self.update_ui_state(True, "launch")
        self.active_thread = BatchLaunchThread(self.adb_manager, ips, pkg, self.log, self.batch_finished, self.stop_event)
        self.active_thread.start()

    def batch_reboot(self):
        if self.active_thread:
            self.stop_batch()
            return
            
        ips = self.device_manager.get_ip_list()
        if not ips:
            self.log("Danh sách IP trống.")
            return
        
        # Reset connected state to prevent stuck button
        self.ui_manager.set_connected_ip(None)
        self.device_manager.set_connected_ip(None)
        
        self.stop_event.clear()
        self.update_ui_state(True, "reboot")
        self.active_thread = BatchRebootThread(self.adb_manager, ips, self.log, self.batch_finished, self.stop_event)
        self.active_thread.start()

    def on_close(self):
        self.stop_batch()
        self.adb_manager.disconnect_device()
        self.root.destroy()
