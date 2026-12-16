# ATIN Mini APK Installer

Công cụ cài đặt APK đơn giản, nhanh chóng cho thiết bị FaceID/máy chấm công.

## Tính năng

- Cài đặt file APK lên thiết bị Android qua mạng
- Giao diện tối giản, dễ sử dụng
- Xác thực địa chỉ IP tự động
- Kiểm tra file APK trước khi cài đặt
- Log hoạt động real-time
- Tự động reboot thiết bị sau khi cài đặt thành công
- Dark mode với theme màu cam đặc trưng

## Cấu trúc thư mục

```
Mini tool/
├── mini_installer.py          # Script chính
├── requirements.txt           # Dependencies
├── build_mini.py              # Script build exe
├── icon.png                   # Icon ứng dụng
├── logo.png                   # Logo ATIN
├── MiniAPKInstaller.spec      # Config PyInstaller
├── build/                     # Thư mục build
├── dist/                      # Thư mục exe
└── scrcpy/                    # Công cụ ADB/scrcpy
```

## Yêu cầu hệ thống

- Python 3.7 trở lên
- Windows 10 trở lên
- ADB (Android Debug Bridge) được cài đặt
- Thiết bị Android đã bật USB Debugging

## Cài đặt

```bash
pip install -r requirements.txt
```

## Cách sử dụng

### Chạy ứng dụng

```bash
python mini_installer.py
```

### Chạy file exe (đã build)

Nếu đã build thành exe, chạy file trong thư mục `dist/`

### Sử dụng giao diện

1. **Nhập địa chỉ IP**:
   - Nhập IP của thiết bị FaceID vào ô "Địa chỉ IP thiết bị"
   - Định dạng: xxx.xxx.xxx.xxx (ví dụ: 192.168.1.100)

2. **Chọn file APK**:
   - Nhấn vào ô "Đường dẫn file APK" hoặc nhấn vào dòng chữ "Chạm để chọn file APK..."
   - Chọn file .apk cần cài đặt từ máy tính
   - Đường dẫn file sẽ hiển thị sau khi chọn

3. **Bắt đầu cài đặt**:
   - Nhấn nút "BẮT ĐẦU CÀI ĐẶT"
   - Nút sẽ đổi thành "ĐANG XỬ LÝ..." trong quá trình cài đặt

4. **Theo dõi log**:
   - Nhật ký hoạt động sẽ hiển thị trong ô log màu xanh lá
   - Xem trạng thái kết nối, cài đặt, reboot

5. **Xem hướng dẫn**:
   - Nhấn nút "Hướng dẫn sử dụng" để xem hướng dẫn nhanh

### Quy trình cài đặt

Khi nhấn "BẮT ĐẦU CÀI ĐẶT", công cụ sẽ thực hiện:

1. **Kiểm tra IP**: Xác định định dạng IP có hợp lệ không
2. **Kiểm tra APK**: Xác định file APK có tồn tại không
3. **Kết nối ADB**: Kết nối tới thiết bị qua IP
4. **Cài đặt APK**: Cài đặt file APK lên thiết bị
5. **Reboot thiết bị**: Khởi động lại thiết bị sau khi cài đặt thành công
6. **Thông báo**: Hiển thị thông báo thành công và đóng ứng dụng

## Build thành exe

```bash
python build_mini.py
```

Hoặc sử dụng PyInstaller trực tiếp:

```bash
pyinstaller MiniAPKInstaller.spec
```

File exe sẽ được tạo trong thư mục `dist/`

## Lệnh ADB sử dụng

- Kết nối: `adb connect <IP>`
- Cài đặt APK: `adb -s <IP> install -r <path_to_apk>`
- Reboot: `adb -s <IP> reboot`

## Giao diện

- **Màu nền chính**: Midnight Blue (#191970)
- **Màu theme**: Cam (#FFA500)
- **Màu nền phụ**: Đen (#000000)
- **Màu text**: Trắng (#FFFFFF)
- **Màu log**: Xanh lá terminal (#00FF00)

## Xử lý lỗi

- **Định dạng IP không hợp lệ**: Kiểm tra lại địa chỉ IP nhập vào
- **Không tìm thấy file APK**: Chọn lại file APK hợp lệ
- **Không thể kết nối tới thiết bị**:
  - Kiểm tra IP của thiết bị
  - Đảm bảo thiết bị và máy tính cùng mạng
  - Kiểm tra thiết bị đã online chưa
- **Lỗi trong quá trình cài đặt**:
  - Kiểm tra dung lượng trống trên thiết bị
  - Kiểm tra quyền truy cập trên thiết bị
  - Thử lại sau khi reboot thiết bị

## Lưu ý

- Thiết bị FaceID và máy tính phải cùng mạng nội bộ
- Đảm bảo thiết bị đã online trước khi cài đặt
- File APK phải hợp lệ và không bị lỗi
- Thiết bị sẽ tự động reboot sau khi cài đặt thành công
- Thư mục scrcpy phải đi kèm với exe để sử dụng ADB
- Nút cài đặt sẽ bị vô hiệu hóa nếu chưa chọn file APK
- Log hiển thị tất cả các bước thực hiện để theo dõi lỗi

## So sánh với ATINApkTool

| Tính năng | Mini Installer | ATINApkTool |
|-----------|---------------|-------------|
| Giao diện | Đơn giản, tối giản | Chuyên nghiệp, 3 panel |
| Số thiết bị | 1 thiết bị | Nhiều thiết bị |
| Cài đặt hàng loạt | Không | Có |
| Xem màn hình | Không | Có (scrcpy) |
| Import IP | Không | Có |
| Log chi tiết | Cơ bản | Chi tiết |
| Reboot tự động | Có | Có (tùy chọn) |
| Phù hợp cho | Cài đặt nhanh | Quản lý nhiều thiết bị |
