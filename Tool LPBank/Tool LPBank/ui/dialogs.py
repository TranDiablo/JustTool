import tkinter as tk
from config import COLORS

def show_guide_window(parent):
    """Hiển thị cửa sổ hướng dẫn sử dụng"""
    guide_win = tk.Toplevel(parent)
    guide_win.title("Hướng dẫn sử dụng")
    
    width, height = 600, 650
    screen_width = guide_win.winfo_screenwidth()
    screen_height = guide_win.winfo_screenheight()
    x = (screen_width // 2) - (width // 2)
    y = (screen_height // 2) - (height // 2)
    
    guide_win.geometry(f"{width}x{height}+{x}+{y}")
    guide_win.configure(bg=COLORS["secondary_bg"])
    guide_win.transient(parent)
    
    tk.Label(
        guide_win, text="HƯỚNG DẪN SỬ DỤNG CHI TIẾT", font=("Arial", 14, "bold"), 
        bg=COLORS["secondary_bg"], fg=COLORS["theme_color"], pady=20
    ).pack()

    guide_text = (
        "1. QUẢN LÝ THIẾT BỊ (Layout Trái):\n"
        "   - Thêm IP: Nhập địa chỉ IP rồi nhấn Enter hoặc nút 'Thêm IP'.\n"
        "   - Nhập danh sách: Nhập nhanh nhiều IP từ file .txt hoặc .xlsx.\n"
        "   - Xóa IP: Chọn IP trong danh sách và nhấn 'Xóa IP'.\n\n"
        "2. ĐIỀU KHIỂN ĐƠN LẺ (Layout Giữa):\n"
        "   - Kết nối: Kết nối ADB tới IP đang chọn. PIN sẽ tự động được lấy.\n"
        "   - Cài đặt: Cài file APK đã chọn vào thiết bị đang kết nối.\n"
        "   - Xem màn: Mở cửa sổ điều khiển màn hình thiết bị (scrcpy).\n"
        "   - Bật App: Khởi động ứng dụng theo Package Name.\n"
        "   - Reboot: Khởi động lại thiết bị đang kết nối.\n"
        "   - PIN: Lấy mã PIN 4 số hiển thị ở Layout Phải.\n\n"
        "3. THAO TÁC HÀNG LOẠT:\n"
        "   - Ping danh sách: Kiểm tra Online và mở màn hình từng máy.\n"
        "   - Cài APK/Bật App/Reboot danh sách: Thực hiện lần lượt cho toàn bộ IP.\n\n"
        "4. LƯU Ý QUAN TRỌNG:\n"
        "   - Mã PIN sẽ quay về '----' khi ngắt kết nối.\n"
        "   - 'GHI CHÚ' sẽ mất khi thoát ứng dụng."
    )

    content_txt = tk.Text(
        guide_win, bg="#1a1a1a", fg=COLORS["text_white"], font=("Arial", 10),
        padx=15, pady=15, wrap="word", relief="flat"
    )
    content_txt.insert(tk.END, guide_text)
    content_txt.config(state=tk.DISABLED)
    content_txt.pack(expand=True, fill="both", padx=20, pady=(0, 20))

    tk.Button(
        guide_win, text="Đóng", command=guide_win.destroy,
        bg=COLORS["button_bg"], fg=COLORS["text_white"], relief="solid", bd=1,
        padx=20, font=("Arial", 10, "bold")
    ).pack(pady=(0, 20))

def ask_package_and_version(parent, title="Nhập thông tin", show_version=True):
    """Dialog nhập package name và version"""
    dialog = tk.Toplevel(parent)
    dialog.title(title)
    dialog.geometry("350x200" if show_version else "350x130")
    dialog.configure(bg=COLORS["secondary_bg"])
    dialog.transient(parent)
    dialog.grab_set()
    
    # Center
    parent.update_idletasks()
    rx, ry = parent.winfo_x(), parent.winfo_y()
    rw, rh = parent.winfo_width(), parent.winfo_height()
    dialog.geometry(f"+{rx + rw//2 - 175}+{ry + rh//2 - 100}")

    tk.Label(dialog, text="Package Name:", bg=COLORS["secondary_bg"], fg=COLORS["text_white"], font=("Arial", 10, "bold")).pack(pady=(15, 0))
    pkg_entry = tk.Entry(dialog, bg="#1a1a1a", fg=COLORS["text_white"], insertbackground=COLORS["text_white"], relief="solid", bd=2)
    pkg_entry.pack(pady=5, padx=30, fill="x")
    pkg_entry.focus_set()
    
    ver_entry = None
    if show_version:
        tk.Label(dialog, text="Version:", bg=COLORS["secondary_bg"], fg=COLORS["text_white"], font=("Arial", 10, "bold")).pack(pady=(5, 0))
        ver_entry = tk.Entry(dialog, bg="#1a1a1a", fg=COLORS["text_white"], insertbackground=COLORS["text_white"], relief="solid", bd=2)
        ver_entry.pack(pady=5, padx=30, fill="x")
        
    res = {"pkg": None, "ver": None, "confirmed": False}
    def on_ok(event=None):
        res["pkg"] = pkg_entry.get().strip()
        if ver_entry: res["ver"] = ver_entry.get().strip()
        res["confirmed"] = True
        dialog.destroy()
        
    tk.Button(dialog, text="XÁC NHẬN", command=on_ok, bg=COLORS["theme_color"], fg=COLORS["secondary_bg"], font=("Arial", 10, "bold"), width=15).pack(pady=15)
    dialog.bind("<Return>", on_ok)
    
    parent.wait_window(dialog)
    
    if not res["confirmed"]:
        return None, None
        
    return res["pkg"], res["ver"]
