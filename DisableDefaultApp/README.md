# Disable Default App Tool

Công cụ vô hiệu hóa các ứng dụng mặc định trên thiết bị Android/FaceID.

## Tính năng

- Disable (ẩn) các ứng dụng mặc định không cần thiết
- Hỗ trợ thao tác trên 1 thiết bị hoặc nhiều thiết bị cùng lúc
- Đọc danh sách package từ file `packages.txt`
- Hỗ trợ comment trong file packages.txt (#, ;, //)
- Tự động tìm kiếm ADB trong nhiều vị trí
- Log các thiết bị không kết nối được

## Cấu trúc thư mục

```
DisableDefaultApp/
├── Disable_app_NoIP.bat          # Disable (không cần IP)
├── Disable_app_default.bat       # Disable trên 1 thiết bị
├── Disable_app_default_IPs.bat   # Disable trên nhiều thiết bị
├── Enable_app.bat                # Enable lại ứng dụng
├── Enable_app_default_IPs.bat    # Enable trên nhiều thiết bị
├── clean_face.bat                # Xóa dữ liệu FaceID
├── clean_face_IPs.bat            # Xóa dữ liệu trên nhiều thiết bị
├── packages.txt                  # Danh sách package cần disable
├── devices.txt                   # Danh sách IP thiết bị
├── devices_clean.txt             # Danh sách IP đã clean
└── scrcpy/                       # Thư mục ADB/scrcpy
```

## Yêu cầu hệ thống

- Windows
- ADB (Android Debug Bridge) được cài đặt
- Thiết bị Android đã bật USB Debugging và Wireless Debugging

## Cách sử dụng

### Disable trên 1 thiết bị

1. Chạy file `Disable_app_default.bat`
2. Nhập địa chỉ IP của thiết bị
3. Script sẽ tự động disable tất cả package trong `packages.txt`

### Disable trên nhiều thiết bị

1. Chỉnh sửa file `devices.txt` để thêm danh sách IP (mỗi dòng một IP)
2. Chỉnh sửa file `packages.txt` để thêm danh sách package cần disable
3. Chạy file `Disable_app_default_IPs.bat`
4. Script sẽ tự động:
   - Đọc danh sách IP từ devices.txt
   - Kết nối và disable từng thiết bị
   - Log các thiết bị không kết nối được

### Enable lại ứng dụng

- **1 thiết bị**: Chạy `Enable_app.bat`
- **Nhiều thiết bị**: Chạy `Enable_app_default_IPs.bat`

## Định dạng file

### devices.txt
Mỗi dòng là một địa chỉ IP:
```
192.168.1.100
192.168.1.101
192.168.1.102
```

### packages.txt
Mỗi dòng là một package name. Hỗ trợ comment:
```
# Đây là comment
com.android.vending
com.google.android.gms
; Comment khác
com.android.music
```

## Các lệnh ADB sử dụng

- Disable: `pm disable-user --user 0 <package>`
- Enable: `pm enable <package>`

## Xử lý lỗi

- **ADB không tìm thấy**: Cài đặt ADB hoặc đặt adb.exe vào thư mục scrcpy/
- **Không kết nối được**: Kiểm tra IP, đảm bảo thiết bị và máy tính cùng mạng
- **Package không tồn tại**: Script sẽ bỏ qua và tiếp tục với package khác

## Lưu ý

- Disable app sẽ ẩn ứng dụng khỏi màn hình chính
- Các app có thể được enable lại bằng script tương ứng
- Một số app hệ thống quan trọng có thể không thể disable
- Thiết bị phải online trước khi chạy script
