import threading
import os
import time
import datetime
import subprocess
from utils.helpers import is_newer_version

class BatchInstallThread(threading.Thread):
    def __init__(self, adb_manager, apk_handler, ip_list, apk_path, target_pkg, target_ver, callback_log, callback_finished, stop_event):
        super().__init__()
        self.adb_manager = adb_manager
        self.apk_handler = apk_handler
        self.ip_list = ip_list
        self.apk_path = apk_path
        self.target_pkg = target_pkg
        self.target_ver = target_ver
        self.callback_log = callback_log
        self.callback_finished = callback_finished
        self.stop_event = stop_event
        self.daemon = True

    def _cleanup_disconnect(self, ip):
        """Disconnect IP cụ thể và tất cả thiết bị trong thread riêng"""
        try:
            self.adb_manager.disconnect_device(ip)
            self.adb_manager.disconnect_all_devices()
        except Exception:
            pass

    def run(self):
        self.callback_log("=" * 80)
        self.callback_log("BẮT ĐẦU CHỨC NĂNG: CÀI APK TOÀN BỘ IP")
        self.callback_log("=" * 80)
        
        # Disconnect all devices before starting batch operation
        self.adb_manager.disconnect_all_devices()
        
        results = {"success": [], "failed": [], "skipped": [], "offline": []}
        
        for ip in self.ip_list:
            if self.stop_event.is_set():
                self.callback_log("Đã dừng cài đặt.")
                threading.Thread(target=self._cleanup_disconnect, args=(ip,), daemon=True).start()
                break
                
            self.callback_log(f"\n--- FACEID IP: {ip} ---")
            
            # Ping check trước khi kết nối
            ping_res = subprocess.run(["ping", "-n", "3", "-w", "1000", ip], capture_output=True, text=True, creationflags=0x08000000)
            if "TTL=" not in ping_res.stdout:
                self.callback_log("Thiết bị Offline (Ping FAIL)")
                results["offline"].append(ip)
                continue
            
            self.callback_log("Thiết bị Online (Ping OK)")
            self.adb_manager.disconnect_device()
            
            # Connect
            success, msg = self.adb_manager.connect_device(ip)
            if not success:
                self.callback_log(msg)
                self.callback_log("ADB KHÔNG THÀNH CÔNG - DỪNG TIẾN TRÌNH")
                results["offline"].append(ip)
                break
                
            # Version check
            if self.target_pkg:
                current_ver = self.adb_manager.get_device_version(ip, self.target_pkg)
                if current_ver:
                    self.callback_log(f"Version hiện tại: {current_ver}")
                    if self.target_ver and not is_newer_version(current_ver, self.target_ver):
                        self.callback_log("Bỏ qua: Version đã đạt yêu cầu")
                        results["skipped"].append(ip)
                        continue
                else:
                    self.callback_log(f"Chưa cài app {self.target_pkg}. Cài mới.")

            # Install
            self.callback_log("Đang cài đặt APK...")
            ok, res_msg = self.apk_handler.install_apk(ip, self.apk_path, stop_event=self.stop_event)
            if ok:
                self.callback_log("Cài đặt thành công.")
                results["success"].append(ip)
                self.adb_manager.reboot_device(ip)
                time.sleep(1)
            else:
                self.callback_log(res_msg)
                results["failed"].append(ip)
                
        self._report(results)
        self.adb_manager.disconnect_all_devices()
        self.callback_finished()

    def _report(self, results):
        self.callback_log("\n" + "=" * 40)
        self.callback_log("BÁO CÁO TỔNG HỢP:")
        for key, value in results.items():
            if value:
                self.callback_log(f"\n--- {key.upper()} ---")
                for ip in value: self.callback_log(ip)
        self.callback_log("\n" + "=" * 40)
        
        # Export to file
        try:
            now = datetime.datetime.now()
            out_name = f"Result_{now.strftime('%d%m%Y_%H%M')}.txt"
            with open(out_name, "w", encoding="utf-8") as f:
                for key, value in results.items():
                    f.write(f"\n{key.upper()}:\n")
                    for ip in value: f.write(f"{ip}\n")
            self.callback_log(f"Đã xuất báo cáo: {out_name}")
        except: pass

class BatchLaunchThread(threading.Thread):
    def __init__(self, adb_manager, ip_list, package_name, callback_log, callback_finished, stop_event):
        super().__init__()
        self.adb_manager = adb_manager
        self.ip_list = ip_list
        self.package_name = package_name
        self.callback_log = callback_log
        self.callback_finished = callback_finished
        self.stop_event = stop_event
        self.daemon = True

    def _cleanup_disconnect(self, ip):
        """Disconnect IP cụ thể và tất cả thiết bị trong thread riêng"""
        try:
            self.adb_manager.disconnect_device(ip)
            self.adb_manager.disconnect_all_devices()
        except Exception:
            pass

    def run(self):
        self.callback_log("=" * 80)
        self.callback_log(f"🚀 BẮT ĐẦU CHỨC NĂNG: BẬT APP {self.package_name} TOÀN BỘ IP")
        self.callback_log("=" * 80)
        
        # Disconnect all devices before starting batch operation
        self.adb_manager.disconnect_all_devices()
        
        for ip in self.ip_list:
            if self.stop_event.is_set():
                self.callback_log("Đã dừng.")
                threading.Thread(target=self._cleanup_disconnect, args=(ip,), daemon=True).start()
                break
            
            self.callback_log(f"\n--- FACEID IP: {ip} ---")
            
            # Ping check trước khi kết nối
            ping_res = subprocess.run(["ping", "-n", "4", "-w", "1000", ip], capture_output=True, text=True, creationflags=0x08000000)
            if "TTL=" not in ping_res.stdout:
                self.callback_log("Thiết bị Offline")
                continue

            self.adb_manager.disconnect_device()
            success, msg = self.adb_manager.connect_device(ip)

            if success:
                if self.adb_manager.launch_app(ip, self.package_name):
                    self.callback_log("Bật app thành công.")
                else:
                    self.callback_log("Lỗi khi bật app.")
            else:
                self.callback_log(msg)
                self.callback_log("ADB KHÔNG THÀNH CÔNG - DỪNG TIẾN TRÌNH")
                break
                
        self.adb_manager.disconnect_all_devices()
        self.callback_log("\nHoàn thành bật app toàn bộ IP!")
        self.callback_finished()

class BatchRebootThread(threading.Thread):
    def __init__(self, adb_manager, ip_list, callback_log, callback_finished, stop_event):
        super().__init__()
        self.adb_manager = adb_manager
        self.ip_list = ip_list
        self.callback_log = callback_log
        self.callback_finished = callback_finished
        self.stop_event = stop_event
        self.daemon = True

    def _cleanup_disconnect(self, ip):
        """Disconnect IP cụ thể và tất cả thiết bị trong thread riêng"""
        try:
            self.adb_manager.disconnect_device(ip)
            self.adb_manager.disconnect_all_devices()
        except Exception:
            pass

    def run(self):
        self.callback_log("=" * 80)
        self.callback_log("BẮT ĐẦU CHỨC NĂNG: REBOOT TOÀN BỘ IP")
        self.callback_log("=" * 80)
        
        # Disconnect all devices before starting batch operation
        self.adb_manager.disconnect_all_devices()
        
        for ip in self.ip_list:
            if self.stop_event.is_set():
                self.callback_log("Đã dừng.")
                threading.Thread(target=self._cleanup_disconnect, args=(ip,), daemon=True).start()
                break
            
            self.callback_log(f"\n--- FACEID IP: {ip} ---")
            
            # Ping check trước khi kết nối
            ping_res = subprocess.run(["ping", "-n", "3", "-w", "1000", ip], capture_output=True, text=True, creationflags=0x08000000)
            if "TTL=" not in ping_res.stdout:
                self.callback_log("Thiết bị Offline")
                continue

            self.adb_manager.disconnect_device()
            success, msg = self.adb_manager.connect_device(ip)

            if success:
                self.adb_manager.reboot_device(ip)
                self.callback_log("Đã gửi lệnh reboot thành công.")
            else:
                self.callback_log(msg)
                self.callback_log("ADB KHÔNG THÀNH CÔNG - DỪNG TIẾN TRÌNH")
                break
                
        self.adb_manager.disconnect_all_devices()
        self.callback_log("\nHoàn thành reboot toàn bộ IP!")
        self.callback_finished()
