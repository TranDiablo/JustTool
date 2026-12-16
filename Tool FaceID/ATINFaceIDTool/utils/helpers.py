def parse_version(version_string):
    """Chuyển chuỗi version thành list số để so sánh"""
    try:
        return [int(p) for p in version_string.split(".")]
    except (ValueError, AttributeError):
        return []

def is_newer_version(current, target):
    """So sánh version hiện tại và version mục tiêu"""
    if not current: return True
    if not target: return False
    
    c_parts = parse_version(current)
    t_parts = parse_version(target)
    
    if not c_parts or not t_parts:
        return target > current
        
    for i in range(max(len(c_parts), len(t_parts))):
        c = c_parts[i] if i < len(c_parts) else 0
        t = t_parts[i] if i < len(t_parts) else 0
        if t > c: return True
        if t < c: return False
    return False

def format_log_message(message, level="INFO"):
    """Format tin nhắn log với level (mở rộng sau này)"""
    return f"[{level}] {message}"
