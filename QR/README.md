# QR Code Generator

Công cụ tạo mã QR với giao diện đồ họa, hỗ trợ thêm logo vào giữa mã QR.

## Tính năng

- Tạo mã QR từ bất kỳ nội dung văn bản nào
- Hỗ trợ thêm logo vào giữa mã QR
- Công cụ crop logo tự động với giao diện kéo thả
- Bo góc cho cả mã QR và logo
- Xem trước mã QR trước khi lưu
- Lưu mã QR dưới dạng PNG

## Cấu trúc thư mục

```
QR/
└── QR/
    ├── qr_tool.py           # Script chính
    └── requirements.txt     # Các thư viện cần thiết
```

## Yêu cầu hệ thống

- Python 3.6 trở lên
- Windows, Linux hoặc macOS

## Cài đặt

```bash
cd QR
pip install -r requirements.txt
```

## Cách sử dụng

### Chạy ứng dụng

```bash
cd QR
python QR/qr_tool.py
```

### Tạo mã QR cơ bản

1. Nhập nội dung vào ô "Nhập nội dung tạo QR"
2. Nhấn nút "Tạo mã QR"
3. Xem preview mã QR
4. Nhấn "Lưu mã QR" để lưu file

### Tạo mã QR có logo

1. Nhập nội dung vào ô "Nhập nội dung tạo QR"
2. Nhấn nút "Chọn logo" để chọn file ảnh logo
3. Sử dụng công cụ crop để cắt logo:
   - Kéo di chuyển khung crop
   - Kéo các góc để resize (giữ tỉ lệ vuông)
   - Nhấn "Cắt và dùng logo" khi hoàn tất
4. Nhấn "Tạo mã QR"
5. Logo sẽ tự động được chèn vào giữa mã QR với bo góc
6. Nhấn "Lưu mã QR" để lưu file

## Định dạng logo hỗ trợ

- PNG
- JPG/JPEG
- BMP
- GIF

## Đặc điểm kỹ thuật

- Logo được tự động resize nếu quá lớn
- Logo có bo góc (rounded corners)
- Mã QR có bo góc
- Logo được chèn vào trung tâm với kích thước 1/4 mã QR
- Hỗ trợ độ trong suốt (alpha channel)

## Xử lý lỗi

- **Không thể mở logo**: Kiểm tra định dạng file ảnh
- **Logo quá lớn**: Công cụ sẽ tự động resize
- **Không thể lưu QR**: Kiểm tra quyền ghi thư mục

## Lưu ý

- Logo nên có dạng vuông hoặc gần vuông
- Logo đơn giản sẽ dễ quét hơn
- Mã QR với logo vẫn có thể quét được nhưng tốc độ có thể chậm hơn
- Logo quá lớn hoặc phức tạp có thể làm giảm khả năng quét
