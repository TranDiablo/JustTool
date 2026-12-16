# Scan IP Face Tool

Công cụ trích xuất địa chỉ IP từ file txt.

## Tính năng

- Đọc file txt và tìm tất cả các địa chỉ IP
- Tự động phát hiện IP từ các dòng chứa từ "ip"
- Xuất danh sách IP ra file txt mới
- Giao diện đơn giản, dễ sử dụng

## Cấu trúc thư mục

```
ScanIpFace/
├── App/                    # File thực thi đã build
│   ├── App.exe            # Tool chính
│   └── icon.ico
└── Code/                  # Mã nguồn
    ├── scan_ip_face.py    # Script chính
    ├── icon.ico
    ├── build/
    └── dist/
```

## Yêu cầu hệ thống

- Python 3.6 trở lên
- Windows, Linux hoặc macOS

## Cách sử dụng

### Sử dụng file exe

1. Mở thư mục `App/`
2. Chạy file `App.exe`
3. Chọn file txt cần quét
4. Chọn thư mục lưu kết quả
5. Nhập tên file kết quả
6. Nhấn "Thực hiện"

### Chạy từ source

```bash
cd Code
python scan_ip_face.py
```

### Build thành exe

```bash
cd Code
pyinstaller --onefile --windowed --icon=icon.ico scan_ip_face.py
```

File exe sẽ được tạo trong thư mục `dist/`

## Định dạng file đầu vào

File txt có thể chứa văn bản bất kỳ. Công cụ sẽ tìm tất cả các địa chỉ IP trong các dòng có chứa từ "ip" (không phân biệt hoa thường).

Ví dụ:
```
Thiết bị 1: ip 192.168.1.100
Device 2 IP: 10.0.0.1
Server IP address: 172.16.0.1
```

Kết quả:
```
192.168.1.100
10.0.0.1
172.16.0.1
```

## Định dạng IP được hỗ trợ

- IPv4: xxx.xxx.xxx.xxx (mỗi phần từ 0-255)
- Ví dụ hợp lệ: 192.168.1.1, 10.0.0.1, 172.16.0.1

## Xử lý lỗi

- **Không tìm thấy IP**: Kiểm tra file có chứa từ "ip" và địa chỉ IP hợp lệ
- **Không thể đọc file**: Kiểm tra quyền truy cập file
- **Không thể ghi file**: Kiểm tra quyền ghi thư mục đích

## Lưu ý

- Công cụ tìm kiếm từ "ip" không phân biệt hoa thường
- Chỉ tìm địa chỉ IPv4
- IP bị trùng sẽ được giữ nguyên
- File đầu ra có đuôi .txt
