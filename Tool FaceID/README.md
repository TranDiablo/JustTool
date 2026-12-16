# ATIN FaceID Tool v1.0.0

Công cụ quản lý và cài đặt ứng dụng cho thiết bị FaceID/máy chấm công.

## Tính năng

- Quản lý và cài đặt APK trên thiết bị Android qua mạng
- Quét và kết nối tự động với thiết bị
- Xem màn hình thiết bị bằng scrcpy
- Giao diện dark mode chuyên nghiệp với 3 panel
- Hỗ trợ nhiều thiết bị cùng lúc
- Ghi chú mở rộng để lưu thông tin khi làm việc

## Cấu trúc thư mục

```
Rmt_FaceID/
├── ATINFaceIDTool/          # Công cụ chính
│   ├── README.md             # Hướng dẫn chi tiết
│   ├── requirements.txt      # Dependencies
│   ├── main.py              # Entry point
│   ├── config.py            # Cấu hình
│   ├── core/                # Logic xử lý
│   ├── ui/                  # Giao diện
│   ├── utils/               # Tiện ích
│   ├── scrcpy/              # Công cụ scrcpy
│   └── threads/             # Xử lý đa luồng
└── App/                     # File exe đã build
```

## Yêu cầu hệ thống

- Python 3.7 trở lên
- Windows 10 trở lên
- ADB (Android Debug Bridge) được cài đặt
- Thiết bị Android đã bật USB Debugging

## Cách sử dụng

### Chạy từ source

```bash
cd ATINFaceIDTool
pip install -r requirements.txt
python main.py
```

### Build thành exe

```bash
cd ATINFaceIDTool
python build_exe.py
```

File exe sẽ được tạo trong thư mục `dist/` với tên `ATINFaceIDTool.exe`

## Chuẩn bị thiết bị Android

1. Bật Developer Options:
   - Settings > About phone > Nhấn 7 lần vào Build number

2. Bật USB Debugging:
   - Settings > Developer options > Bật USB debugging
   - Bật Wireless debugging (Android 11+)

3. Kết nối qua mạng:
   - Kết nối USB: `adb tcpip 5555`
   - Ngắt USB, lấy IP từ Settings > About phone > Status

## Thay đổi trong phiên bản 1.0.0

- Đổi tên từ ATINApkTool thành ATINFaceIDTool
- Bỏ hoàn toàn chức năng lấy mã PIN thiết bị
- Mở rộng vùng ghi chú để chiếm hết layout panel phải
- Tăng height của log area lên 20 dòng
