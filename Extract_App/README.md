# APK Data Extractor

Công cụ trích xuất dữ liệu từ file APK Android.

## Cài đặt

1. Cài đặt Python 3.8 trở lên
2. Cài đặt các dependencies:
```bash
pip install -r requirements.txt
```

## Sử dụng

```bash
python src/main.py <đường_dẫn_file_apk>
```

## Tính năng

- Trích xuất thông tin cơ bản của ứng dụng
- Trích xuất các file resources
- Trích xuất mã nguồn Smali
- Trích xuất AndroidManifest.xml
- Trích xuất các file assets

## Cấu trúc thư mục

- `src/`: Mã nguồn chính
  - `extractors/`: Các module trích xuất dữ liệu
  - `utils/`: Các tiện ích hỗ trợ
  - `models/`: Các model dữ liệu
- `tests/`: Các test case 