import re

def validate_ip_input(text):
    """Kiểm tra ký tự nhập vào ô IP (chỉ cho phép số và dấu chấm)"""
    return all(c.isdigit() or c == "." for c in text)

def validate_ip_format(ip):
    """Kiểm tra định dạng IP 4 số (0-255)"""
    parts = ip.split(".")
    if len(parts) != 4:
        return False
    try:
        return all(0 <= int(part) <= 255 for part in parts)
    except ValueError:
        return False
