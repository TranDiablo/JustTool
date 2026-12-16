import subprocess
import os
from utils.logger import setup_logger

class ADBUtils:
    def __init__(self):
        self.logger = setup_logger()
        self.connected_devices = set()  # Lưu danh sách thiết bị đã kết nối

    def connect_device(self, ip_address, port=5555):
        """Kết nối đến thiết bị qua IP"""
        try:
            # Kiểm tra xem thiết bị đã được kết nối chưa
            if f"{ip_address}:{port}" in self.connected_devices:
                self.logger.info(f"Thiết bị {ip_address}:{port} đã được kết nối")
                return True

            # Kết nối đến thiết bị
            result = subprocess.run(
                ['adb', 'connect', f"{ip_address}:{port}"],
                capture_output=True,
                text=True
            )
            
            if "connected" in result.stdout.lower():
                self.connected_devices.add(f"{ip_address}:{port}")
                self.logger.info(f"Kết nối thành công đến {ip_address}:{port}")
                return True
            else:
                self.logger.error(f"Không thể kết nối đến {ip_address}:{port}")
                return False
        except Exception as e:
            self.logger.error(f"Lỗi khi kết nối: {str(e)}")
            return False

    def disconnect_device(self, ip_address, port=5555):
        """Ngắt kết nối với thiết bị"""
        try:
            result = subprocess.run(
                ['adb', 'disconnect', f"{ip_address}:{port}"],
                capture_output=True,
                text=True
            )
            if f"{ip_address}:{port}" in self.connected_devices:
                self.connected_devices.remove(f"{ip_address}:{port}")
            self.logger.info(f"Đã ngắt kết nối với {ip_address}:{port}")
            return True
        except Exception as e:
            self.logger.error(f"Lỗi khi ngắt kết nối: {str(e)}")
            return False

    def disconnect_all(self):
        """Ngắt kết nối với tất cả thiết bị"""
        for device in list(self.connected_devices):
            ip, port = device.split(':')
            self.disconnect_device(ip, port)

    def get_connected_devices(self):
        """Lấy danh sách thiết bị đang kết nối"""
        try:
            result = subprocess.run(['adb', 'devices'], capture_output=True, text=True)
            devices = []
            for line in result.stdout.split('\n')[1:]:  # Bỏ qua dòng đầu tiên
                if line.strip() and 'device' in line:
                    devices.append(line.split('\t')[0])
            return devices
        except Exception as e:
            self.logger.error(f"Lỗi khi lấy danh sách thiết bị: {str(e)}")
            return []

    def get_installed_packages(self, device_id):
        """Lấy danh sách package đã cài đặt trên thiết bị"""
        try:
            result = subprocess.run(
                ['adb', '-s', device_id, 'shell', 'pm', 'list', 'packages'],
                capture_output=True,
                text=True
            )
            packages = []
            for line in result.stdout.split('\n'):
                if line.strip():
                    packages.append(line.replace('package:', '').strip())
            return packages
        except Exception as e:
            self.logger.error(f"Lỗi khi lấy danh sách package: {str(e)}")
            return []

    def get_package_path(self, device_id, package_name):
        """Lấy đường dẫn của package trên thiết bị"""
        try:
            result = subprocess.run(
                ['adb', '-s', device_id, 'shell', 'pm', 'path', package_name],
                capture_output=True,
                text=True
            )
            path = result.stdout.strip().replace('package:', '')
            return path
        except Exception as e:
            self.logger.error(f"Lỗi khi lấy đường dẫn package: {str(e)}")
            return None

    def pull_apk(self, device_id, package_path, output_path):
        """Kéo file APK từ thiết bị về máy"""
        try:
            subprocess.run(
                ['adb', '-s', device_id, 'pull', package_path, output_path],
                check=True
            )
            return True
        except Exception as e:
            self.logger.error(f"Lỗi khi kéo file APK: {str(e)}")
            return False
 