# ATIN Apk Tool Suite - Quản lý FaceID

Bộ công cụ quản lý và cài đặt ứng dụng cho thiết bị FaceID/máy chấm công LPBank.

## Các công cụ

Thư mục này chứa 2 công cụ riêng biệt:

### 1. [Tool LPBank](./Tool LPBank/) - Công cụ quản lý chuyên nghiệp
- Quản lý và cài đặt APK trên thiết bị Android qua mạng
- Quét và kết nối tự động với thiết bị
- Xem màn hình thiết bị bằng scrcpy
- Giao diện dark mode chuyên nghiệp với 3 panel
- Hỗ trợ nhiều thiết bị cùng lúc
- Phù hợp cho quản lý nhiều thiết bị

### 2. [Mini tool](./Mini%20tool/) - Công cụ cài đặt nhỏ gọn
- Cài đặt đơn giản và nhanh chóng trên 1 thiết bị
- Giao diện tối giản, dễ sử dụng
- Tự động reboot sau khi cài đặt
- Phù hợp cho cài đặt nhanh trên một thiết bị

## Cấu trúc thư mục

```
ApkLpBank/
├── Tool LPBank/              # Công cụ quản lý chuyên nghiệp
│   ├── README.md             # Hướng dẫn chi tiết
│   ├── requirements.txt      # Dependencies
│   ├── main.py              # Entry point
│   ├── config.py            # Cấu hình
│   ├── core/                # Logic xử lý
│   ├── ui/                  # Giao diện
│   ├── utils/               # Tiện ích
│   ├── scrcpy/              # Công cụ scrcpy
│   └── threads/             # Xử lý đa luồng
├── Mini tool/               # Công cụ cài đặt nhỏ gọn
│   ├── README.md             # Hướng dẫn chi tiết
│   ├── requirements.txt      # Dependencies
│   ├── mini_installer.py    # Script cài đặt đơn giản
│   └── scrcpy/
└── App/                     # Icon chung
```

## Yêu cầu hệ thống chung

- Python 3.7 trở lên
- Windows 10 trở lên
- ADB (Android Debug Bridge) được cài đặt
- Thiết bị Android đã bật USB Debugging

## Chuẩn bị thiết bị Android

1. Bật Developer Options:
   - Settings > About phone > Nhấn 7 lần vào Build number

2. Bật USB Debugging:
   - Settings > Developer options > Bật USB debugging
   - Bật Wireless debugging (Android 11+)

3. Kết nối qua mạng:
   - Kết nối USB: `adb tcpip 5555`
   - Ngắt USB, lấy IP từ Settings > About phone > Status

## Chọn công cụ phù hợp

- **Tool LPBank**: Dùng khi cần quản lý nhiều thiết bị, cần các tính năng nâng cao
- **Mini tool**: Dùng khi cần cài đặt nhanh trên một thiết bị

## Xem hướng dẫn chi tiết

Xem README.md trong từng thư mục con để biết chi tiết cách sử dụng từng công cụ.
