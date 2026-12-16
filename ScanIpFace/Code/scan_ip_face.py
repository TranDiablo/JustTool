import re
from datetime import datetime
from tkinter import Tk, filedialog, Button, Label, StringVar, messagebox, Entry
import os

VERSION = "1.0.0"

# Hàm xử lý chính - đọc file txt
def process_txt_file(input_path, output_dir, output_filename, status_label):
    try:
        ip_list = []
        with open(input_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if 'ip' in line.lower():
                    # Tìm IP đầu tiên xuất hiện trong dòng
                    match = re.search(r'(\d{1,3}(?:\.\d{1,3}){3})', line)
                    if match:
                        ip = match.group(1)
                        ip_list.append(ip)
        
        if not ip_list:
            messagebox.showwarning('Không có dữ liệu', 'Không tìm thấy IP nào trong file!')
            status_label.set('Không tìm thấy IP nào')
            return
        
        # Tạo tên file đầu ra
        if not output_filename.strip():
            messagebox.showwarning('Thiếu tên file', 'Vui lòng nhập tên file kết quả!')
            return
        
        # Thêm đuôi .txt nếu chưa có
        if not output_filename.endswith('.txt'):
            output_filename += '.txt'
        
        output_path = os.path.join(output_dir, output_filename)
        
        # Ghi file txt chỉ chứa danh sách IP
        with open(output_path, 'w', encoding='utf-8') as f:
            for ip in ip_list:
                f.write(f'{ip}\n')
        
        messagebox.showinfo('Hoàn thành', f'Đã xuất {len(ip_list)} IP vào file:\n{output_path}')
        status_label.set(f'Đã xuất {len(ip_list)} IP: {output_path}')
        
    except Exception as e:
        messagebox.showerror('Lỗi', str(e))
        status_label.set(f'Lỗi: {e}')

# Giao diện Tkinter giữ nguyên
root = Tk()
root.title(f'Scan IP Face Tool v{VERSION}')
root.geometry('600x300')
root.iconbitmap('icon.ico')

selected_file = StringVar()
selected_dir = StringVar()
output_filename = StringVar()
status_text = StringVar()

selected_file.set('Chưa chọn file txt')
selected_dir.set('Chưa chọn thư mục lưu')
output_filename.set('Danh sách IP')
status_text.set('')

def choose_file():
    file_path = filedialog.askopenfilename(
        title='Chọn file txt cần quét',
        filetypes=[('Text Files', '*.txt'), ('All Files', '*.*')]
    )
    if file_path:
        selected_file.set(file_path)

def choose_dir():
    dir_path = filedialog.askdirectory(title='Chọn thư mục lưu file kết quả')
    if dir_path:
        selected_dir.set(dir_path)

def run_process():
    file_path = selected_file.get()
    dir_path = selected_dir.get()
    filename = output_filename.get()
    if not os.path.isfile(file_path):
        messagebox.showwarning('Thiếu file', 'Vui lòng chọn file txt hợp lệ!')
        return
    if not os.path.isdir(dir_path):
        messagebox.showwarning('Thiếu thư mục', 'Vui lòng chọn thư mục lưu kết quả!')
        return
    status_text.set('Đang xử lý...')
    root.update()
    process_txt_file(file_path, dir_path, filename, status_text)

# Các thành phần giao diện
Label(root, text='Chọn file txt:').pack(anchor='w', padx=20, pady=(20,0))
Button(root, text='Chọn file', command=choose_file).pack(anchor='w', padx=20)
Label(root, textvariable=selected_file, fg='blue').pack(anchor='w', padx=40)

Label(root, text='Chọn thư mục lưu file kết quả:').pack(anchor='w', padx=20, pady=(10,0))
Button(root, text='Chọn thư mục', command=choose_dir).pack(anchor='w', padx=20)
Label(root, textvariable=selected_dir, fg='blue').pack(anchor='w', padx=40)

Label(root, text='Tên file kết quả:').pack(anchor='w', padx=20, pady=(10,0))
Entry(root, textvariable=output_filename, width=40).pack(anchor='w', padx=20)

Button(root, text='Thực hiện', command=run_process, bg='green', fg='white', width=15).pack(pady=15)
Label(root, textvariable=status_text, fg='red').pack(pady=(5,0))

root.mainloop() 