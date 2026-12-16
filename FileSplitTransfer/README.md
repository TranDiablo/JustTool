# APK Split Transfer Tool

Công cụ giúp chia nhỏ file APK và chuyển lên thiết bị Android qua mạng.

## Yêu cầu hệ thống

1. Python 3.x
2. ADB (Android Debug Bridge) đã được cài đặt và thêm vào PATH
3. Thiết bị Android đã bật chế độ Debug qua USB và cho phép Debug qua mạng

## Cài đặt

1. Clone repository này về máy
2. Không cần cài thêm thư viện Python (chỉ dùng thư viện chuẩn)
3. Đảm bảo ADB đã được cài đặt và thêm vào PATH

## Cách sử dụng

1. Chạy chương trình:

   ```bash
   python main.py
   ```

2. Các bước thực hiện:

   - Chọn file APK cần chuyển
   - Nhập IP của thiết bị Android và nhấn "Connect"
   - Nhấn "Split" để chia nhỏ file
   - Chọn các file cần chuyển (có thể dùng checkbox "Select All")
   - Nhấn "Transfer" để bắt đầu chuyển file

3. Kết quả:
   - File APK sẽ được chia thành các phần 40MB
   - Các phần được chuyển vào thư mục `/sdcard/download/afksplit/`
   - File APK hoàn chỉnh sẽ được gộp lại tại `/sdcard/download/`
   - Các file tạm sẽ tự động được dọn dẹp

## Chuẩn bị thiết bị Android

1. Bật chế độ Developer Options:

   - Vào Settings > About phone
   - Nhấn 7 lần vào Build number

2. Bật USB Debugging:

   - Vào Settings > Developer options
   - Bật USB debugging
   - Bật Wireless debugging (với Android 11+)

3. Kết nối ADB qua mạng:
   - Kết nối thiết bị qua USB
   - Chạy lệnh: `adb tcpip 5555`
   - Ngắt kết nối USB
   - Lấy IP của thiết bị Android (Settings > About phone > Status > IP address)
   - Dùng IP này để kết nối trong tool

## Xử lý lỗi

1. Lỗi kết nối:

   - Kiểm tra IP của thiết bị
   - Đảm bảo thiết bị và máy tính trong cùng mạng
   - Thử kết nối lại USB và chạy lại `adb tcpip 5555`

2. Lỗi chuyển file:
   - Kiểm tra dung lượng trống trên thiết bị
   - Đảm bảo có quyền ghi vào thư mục download
   - Thử khởi động lại ADB server

## Lưu ý

- Tool sẽ tự tạo và xóa thư mục tạm trên máy tính
- Các file tạm trên Android cũng sẽ được dọn dẹp sau khi hoàn thành
- Nếu quá trình bị gián đoạn, có thể cần xóa thủ công các file trong `/sdcard/download/afksplit/`
