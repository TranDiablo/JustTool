import subprocess
import os

class APKHandler:
    def __init__(self, adb_manager):
        self.adb_manager = adb_manager

    def install_apk(self, ip, apk_path, stop_event=None):
        """Cài đặt APK lên một thiết bị cụ thể"""
        if not os.path.exists(apk_path):
            return False, "File APK không tồn tại"
            
        cmd = ["-s", ip, "install", "-r", "-d", apk_path]
        result = self.adb_manager.execute_adb_command(cmd, timeout=None, stop_event=stop_event)
        
        if result and "success" in result.stdout.lower():
            return True, "Cài đặt thành công"
        return False, f"Thất bại: {result.stdout if result else 'Timeout'}"

    def uninstall_app(self, ip, package_name):
        """Gỡ cài đặt app"""
        cmd = ["-s", ip, "uninstall", package_name]
        result = self.adb_manager.execute_adb_command(cmd)
        return result is not None and "success" in result.stdout.lower()
