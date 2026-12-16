import threading
import time

class PingMonitorThread(threading.Thread):
    def __init__(self, device_manager, ip_list, callback_log, callback_finished, stop_event, callback_set_connected=None):
        super().__init__()
        self.device_manager = device_manager
        self.ip_list = ip_list
        self.callback_log = callback_log
        self.callback_finished = callback_finished
        self.stop_event = stop_event
        self.callback_set_connected = callback_set_connected
        self.daemon = True

    def _cleanup_disconnect(self, ip):
        """Disconnect IP cụ thể và tất cả thiết bị trong thread riêng"""
        try:
            self.device_manager.adb_manager.disconnect_device(ip)
            self.device_manager.adb_manager.disconnect_all_devices()
        except Exception as e:
            pass

    def run(self):
        self.callback_log("=" * 80)
        self.callback_log("BẮT ĐẦU CHỨC NĂNG: PING TOÀN BỘ IP")
        self.callback_log("=" * 80)
        
        # Disconnect all devices before starting batch operation
        if hasattr(self.device_manager, 'adb_manager') and self.device_manager.adb_manager:
            self.device_manager.adb_manager.disconnect_all_devices()
            self.callback_log("")
        else:
            self.callback_log("Lỗi: device_manager không có adb_manager!")
        
        
        for ip in self.ip_list:
            if self.stop_event.is_set():
                self.callback_log("Đã dừng ping.")
                
                # Disconnect in separate thread to avoid blocking
                if hasattr(self.device_manager, 'adb_manager') and self.device_manager.adb_manager:
                    threading.Thread(target=self._cleanup_disconnect, args=(ip,), daemon=True).start()
                break
            
            # Set current ping IP for button operations
            if hasattr(self.device_manager, 'set_current_ping_ip'):
                self.device_manager.set_current_ping_ip(ip)
                
            self.callback_log(f"\n--- FACEID IP: {ip} ---")
            success, details = self.device_manager.ping_device(ip)
            
            if success:
                for line in details:
                    self.callback_log(line)
                self.callback_log("Thiết bị ping OK")
                
                # Connect ADB trước khi mở scrcpy
                self.callback_log("Đang kết nối ADB...")
                connect_success, connect_msg = self.device_manager.adb_manager.connect_device(ip)
                if connect_success:
                    # Update UI state to show connected
                    if self.callback_set_connected:
                        self.callback_set_connected(ip)
                    
                    # Auto lấy PIN khi connect thành công
                    self.callback_log("Đang lấy PIN...")
                    pin = self.device_manager.adb_manager.get_device_pin(ip)
                    if pin:
                        self.callback_log(f"Đã lấy được PIN: {pin}")
                    else:
                        self.callback_log("Lỗi khi lấy PIN.")
                    
                    # Logic: Mở scrcpy và đợi user tắt (theo app cũ)
                    proc = self.device_manager.adb_manager.open_scrcpy(ip)
                    if proc:
                        self.callback_log("Đang mở màn thiết bị. Đóng cửa sổ scrcpy để tiếp tục.")
                        # Poll instead of wait to allow stopping
                        while proc.poll() is None:
                            if self.stop_event.is_set():
                                proc.terminate()
                                try:
                                    proc.wait(timeout=2)
                                except:
                                    proc.kill()
                                break
                            time.sleep(0.1)
                        
                        # Disconnect sau khi đóng scrcpy
                        self.device_manager.adb_manager.disconnect_device(ip)
                        
                        # Clear connected state after scrcpy closes
                        if self.callback_set_connected:
                            self.callback_set_connected(None)
                    else:
                        self.callback_log("Không thể mở màn hình thiết bị.")
                        # Clear connected state if scrcpy failed
                        if self.callback_set_connected:
                            self.callback_set_connected(None)
                else:
                    self.callback_log(f"Kết nối ADB thất bại: {connect_msg}")
            else:
                self.callback_log("Không thể ping thiết bị")
                
        # Disconnect tất cả khi kết thúc
        self.device_manager.adb_manager.disconnect_all_devices()
        
        # Clear current ping IP when batch finishes
        if hasattr(self.device_manager, 'set_current_ping_ip'):
            self.device_manager.set_current_ping_ip(None)
        
        self.callback_log("\nHoàn thành ping toàn bộ IP!")
        self.callback_finished()
