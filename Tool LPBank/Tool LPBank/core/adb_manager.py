import subprocess
import re
import os
from config import PATHS, APP_CONFIG

class ADBManager:
    def __init__(self, adb_path=None):
        self.adb_path = adb_path or PATHS["adb"]
        self.timeout = APP_CONFIG["adb_timeout"]

    def execute_adb_command(self, cmd_args, timeout=None, capture_output=True, shell=False, stop_event=None):
        """Thực thi lệnh ADB cơ bản"""
        full_cmd = [self.adb_path] + cmd_args if not shell else f'"{self.adb_path}" {" ".join(cmd_args)}'
        
        try:
            if stop_event is not None:
                # Use Popen for interruptible commands
                proc = subprocess.Popen(
                    full_cmd,
                    stdout=subprocess.PIPE if capture_output else None,
                    stderr=subprocess.PIPE if capture_output else None,
                    text=True,
                    shell=shell,
                    creationflags=0x08000000
                )
                # Poll while checking stop_event
                while proc.poll() is None:
                    if stop_event.is_set():
                        proc.terminate()
                        proc.wait()
                        return None
                    import time
                    time.sleep(0.1)
                
                result = type('obj', (object,), {
                    'stdout': proc.stdout.read() if proc.stdout else '',
                    'stderr': proc.stderr.read() if proc.stderr else '',
                    'returncode': proc.returncode
                })()
                return result
            else:
                result = subprocess.run(
                    full_cmd,
                    capture_output=capture_output,
                    text=True,
                    shell=shell,
                    creationflags=0x08000000, # CREATE_NO_WINDOW
                    timeout=timeout,
                    check=False
                )
                return result
        except subprocess.TimeoutExpired as e:
            return None
        except Exception as e:
            return None

    def connect_device(self, ip):
        """Kết nối tới một thiết bị qua IP"""
        result = self.execute_adb_command(["connect", ip], timeout=5)
        if result:
            output = result.stdout.strip().lower() or result.stderr.strip().lower()
            if "connected to" in output or "already connected to" in output:
                return True, "Thiết bị Online"
            return False, f"Offline: {output}"
        return False, "Thiết bị Offline (Timeout)"

    def disconnect_device(self, ip=None):
        """Ngắt kết nối thiết bị"""
        args = ["disconnect"]
        if ip:
            args.append(ip)
        self.execute_adb_command(args)

    def disconnect_all_devices(self):
        """Ngắt kết nối tất cả thiết bị"""
        self.execute_adb_command(["disconnect"])

    def is_device_connected(self, ip):
        """Kiểm tra xem thiết bị có đang connect không"""
        result = self.execute_adb_command(["devices"])
        if result:
            return ip in result.stdout
        return False

    def get_device_pin(self, ip):
        """Lấy mã PIN từ thiết bị qua dumpsys"""
        # Lệnh: adb shell dumpsys activity service com.atin.ltdt/.service.KeepAliveService | findstr PIN
        cmd = ["-s", ip, "shell", "dumpsys activity service com.atin.ltdt/.service.KeepAliveService | findstr PIN"]
        result = self.execute_adb_command(cmd, shell=True, timeout=10)
        
        if result and result.stdout:
            match = re.search(r"PIN=(\d{4})", result.stdout)
            if match:
                return match.group(1)
        return None

    def get_device_version(self, ip, package_name):
        """Lấy version của app trên thiết bị"""
        cmd = ["-s", ip, "shell", f"dumpsys package {package_name}"]
        result = self.execute_adb_command(cmd, timeout=10)
        if result and result.stdout:
            for line in result.stdout.splitlines():
                if "versionName=" in line:
                    return line.split("versionName=")[1].strip()
        return None

    def launch_app(self, ip, package_name):
        """Bật app qua monkey"""
        cmd = ["-s", ip, "shell", f"monkey -p {package_name} -c android.intent.category.LAUNCHER 1"]
        result = self.execute_adb_command(cmd, timeout=10)
        return result is not None and "Events injected: 1" in result.stdout

    def reboot_device(self, ip):
        """Reboot thiết bị"""
        self.execute_adb_command(["-s", ip, "reboot"])

    def open_scrcpy(self, ip):
        """Mở scrcpy cho thiết bị"""
        try:
            return subprocess.Popen(
                [PATHS["scrcpy"], "--serial", ip, "--no-audio"],
                creationflags=0x08000000
            )
        except Exception:
            return None
