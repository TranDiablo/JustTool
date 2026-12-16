import subprocess
from utils.validators import validate_ip_format

class DeviceManager:
    def __init__(self, adb_manager):
        self.adb_manager = adb_manager
        self.ip_list = []
        self.connected_ip = None
        self.current_ping_ip = None

    def add_ip(self, ip):
        """Thêm IP vào danh sách nếu hợp lệ và chưa tồn tại"""
        if validate_ip_format(ip) and ip not in self.ip_list:
            self.ip_list.append(ip)
            return True
        return False

    def remove_ip(self, ip):
        """Xóa IP khỏi danh sách"""
        if ip in self.ip_list:
            self.ip_list.remove(ip)
            return True
        return False

    def clear_list(self):
        self.ip_list = []

    def get_ip_list(self):
        return self.ip_list

    def ping_device(self, ip):
        """Ping thiết bị để kiểm tra kết nối mạng"""
        try:
            result = subprocess.run(
                ["ping", "-n", "4", "-w", "1000", ip],
                capture_output=True,
                text=True,
                check=False,
                creationflags=0x08000000
            )
            # Chỉ coi là thành công nếu có dòng chứa "TTL=" (chắc chắn là có phản hồi từ đích)
            reply_lines = [line.strip() for line in result.stdout.splitlines() if "TTL=" in line]
            return len(reply_lines) > 0, reply_lines
        except Exception:
            return False, []

    def import_from_file(self, filepath):
        """Nhập danh sách IP từ file .txt hoặc .xlsx"""
        new_ips = []
        errors = []
        
        if filepath.lower().endswith(".txt"):
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    for line_num, line in enumerate(f, 1):
                        ip = line.strip()
                        if not ip: continue
                        if validate_ip_format(ip):
                            if ip not in self.ip_list and ip not in new_ips:
                                new_ips.append(ip)
                            else:
                                errors.append(f"Dòng {line_num}: IP '{ip}' đã tồn tại")
                        else:
                            errors.append(f"Dòng {line_num}: IP '{ip}' không hợp lệ")
            except Exception as e:
                return False, [], [f"Lỗi đọc file TXT: {e}"]

        elif filepath.lower().endswith(".xlsx"):
            try:
                import openpyxl
                wb = openpyxl.load_workbook(filepath)
                ws = wb.active
                for row_num, row in enumerate(ws.iter_rows(values_only=True), 1):
                    if not row: continue
                    for cell in row:
                        if cell:
                            cell_str = str(cell).strip()
                            if validate_ip_format(cell_str):
                                if cell_str not in self.ip_list and cell_str not in new_ips:
                                    new_ips.append(cell_str)
                                    break # Chỉ lấy 1 IP mỗi dòng
                            # Note: Excel logic original is more complex, but this covers the basics
            except ImportError:
                return False, [], ["Chưa cài thư viện openpyxl"]
            except Exception as e:
                return False, [], [f"Lỗi đọc file Excel: {e}"]
        
        for ip in new_ips:
            self.add_ip(ip)
            
        return True, new_ips, errors

    def set_connected_ip(self, ip):
        self.connected_ip = ip

    def get_connected_ip(self):
        return self.connected_ip

    def set_current_ping_ip(self, ip):
        self.current_ping_ip = ip

    def get_current_ping_ip(self):
        return self.current_ping_ip
