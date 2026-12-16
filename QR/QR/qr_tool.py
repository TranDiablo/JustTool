import tkinter as tk

from tkinter import messagebox, filedialog, Toplevel, Canvas
import qrcode
from PIL import Image, ImageTk, ImageDraw
import os

VERSION = "1.0.0"

class QRCodeGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title(f"QR Code Generator v{VERSION}")
        self.root.geometry("400x550")
        self.root.resizable(False, False)

        self.label = tk.Label(root, text="Nhập nội dung tạo QR:", font=("Arial", 14))
        self.label.pack(pady=10)

        self.entry = tk.Entry(root, font=("Arial", 14), width=30)
        self.entry.pack(pady=10)

        self.logo_path = None
        self.logo_image = None  # PIL Image đã crop
        self.logo_label = tk.Label(root, text="Chưa chọn logo", font=("Arial", 10), fg="gray")
        self.logo_label.pack(pady=2)

        self.logo_button = tk.Button(root, text="Chọn logo", command=self.choose_logo, font=("Arial", 12))
        self.logo_button.pack(pady=2)

        self.generate_button = tk.Button(root, text="Tạo mã QR", command=self.generate_qr, font=("Arial", 12))
        self.generate_button.pack(pady=5)

        self.qr_canvas = tk.Label(root)
        self.qr_canvas.pack(pady=10)

        self.save_button = tk.Button(root, text="Lưu mã QR", command=self.save_qr, font=("Arial", 12), state=tk.DISABLED)
        self.save_button.pack(pady=5)

        self.qr_image = None  # Biến lưu ảnh để hiển thị và lưu

    def choose_logo(self):
        file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.png;*.jpg;*.jpeg;*.bmp;*.gif")])
        if file_path and os.path.isfile(file_path):
            try:
                img = Image.open(file_path)
                qr_size = 290
                max_logo_size = qr_size // 4
                if img.width != img.height or img.width > max_logo_size or img.height > max_logo_size:
                    cropped = self.crop_square_move_resize(img, max_logo_size)
                    if cropped is not None:
                        self.logo_image = cropped
                        self.logo_path = file_path
                        self.logo_label.config(text=f"Logo đã crop: {os.path.basename(file_path)}", fg="green")
                    else:
                        self.logo_image = None
                        self.logo_path = None
                        self.logo_label.config(text="Chưa chọn logo", fg="gray")
                else:
                    self.logo_image = img
                    self.logo_path = file_path
                    self.logo_label.config(text=f"Logo: {os.path.basename(file_path)}", fg="green")
            except Exception as e:
                messagebox.showerror("Lỗi logo", f"Không thể mở logo: {e}")
                self.logo_image = None
                self.logo_path = None
                self.logo_label.config(text="Chưa chọn logo", fg="gray")
        else:
            self.logo_image = None
            self.logo_path = None
            self.logo_label.config(text="Chưa chọn logo", fg="gray")

    def crop_square_move_resize(self, pil_image, box_size):
        crop_win = Toplevel(self.root)
        crop_win.title("Crop logo")
        crop_win.resizable(False, False)
        img_w, img_h = pil_image.size
        scale = min(400 / img_w, 400 / img_h, 1)
        disp_w, disp_h = int(img_w * scale), int(img_h * scale)
        disp_img = pil_image.resize((disp_w, disp_h), Image.LANCZOS)
        tk_img = ImageTk.PhotoImage(disp_img)
        canvas = Canvas(crop_win, width=disp_w, height=disp_h, cursor="arrow")
        canvas.pack()
        canvas.create_image(0, 0, anchor="nw", image=tk_img)
        # Khung crop mặc định là hình vuông lớn nhất ở giữa
        side = min(disp_w, disp_h)
        min_side = max(30, side // 8)  # Kích thước nhỏ nhất cho crop
        x0 = (disp_w - side) // 2
        y0 = (disp_h - side) // 2
        x1 = x0 + side
        y1 = y0 + side
        rect = canvas.create_rectangle(x0, y0, x1, y1, outline="red", width=2)
        # Vẽ lưới trong khung crop
        def draw_grid(x0, y0, x1, y1):
            step = (x1 - x0) // 3
            for i in range(1, 3):
                canvas.create_line(x0 + i*step, y0, x0 + i*step, y1, fill="white", dash=(2,2), tags="grid")
                canvas.create_line(x0, y0 + i*step, x1, y0 + i*step, fill="white", dash=(2,2), tags="grid")
        draw_grid(x0, y0, x1, y1)
        # Di chuyển và resize
        drag = {"action": None, "x": 0, "y": 0, "rect": [x0, y0, x1, y1]}
        resize_margin = 10
        def point_in_rect(x, y, rect):
            return rect[0] <= x <= rect[2] and rect[1] <= y <= rect[3]
        def point_near_corner(x, y, rect):
            # Trả về góc nếu gần góc, None nếu không
            if abs(x - rect[0]) <= resize_margin and abs(y - rect[1]) <= resize_margin:
                return 'tl'
            if abs(x - rect[2]) <= resize_margin and abs(y - rect[1]) <= resize_margin:
                return 'tr'
            if abs(x - rect[0]) <= resize_margin and abs(y - rect[3]) <= resize_margin:
                return 'bl'
            if abs(x - rect[2]) <= resize_margin and abs(y - rect[3]) <= resize_margin:
                return 'br'
            return None
        def set_cursor(event):
            rect_coords = [int(c) for c in canvas.coords(rect)]
            corner = point_near_corner(event.x, event.y, rect_coords)
            if corner:
                canvas.config(cursor="sizing")
            elif point_in_rect(event.x, event.y, rect_coords):
                canvas.config(cursor="fleur")
            else:
                canvas.config(cursor="arrow")
        def on_press(event):
            rect_coords = [int(c) for c in canvas.coords(rect)]
            corner = point_near_corner(event.x, event.y, rect_coords)
            if corner:
                drag["action"] = corner
            elif point_in_rect(event.x, event.y, rect_coords):
                drag["action"] = "move"
            else:
                drag["action"] = None
            drag["x"] = event.x
            drag["y"] = event.y
            drag["rect"] = rect_coords
        def on_drag(event):
            if not drag["action"]:
                return
            dx = event.x - drag["x"]
            dy = event.y - drag["y"]
            x0, y0, x1, y1 = drag["rect"]
            if drag["action"] == "move":
                new_x0 = min(max(x0 + dx, 0), disp_w - (x1 - x0))
                new_y0 = min(max(y0 + dy, 0), disp_h - (y1 - y0))
                new_x1 = new_x0 + (x1 - x0)
                new_y1 = new_y0 + (y1 - y0)
            else:
                # Resize giữ tỉ lệ vuông
                if drag["action"] == "tl":
                    new_x0 = min(max(x0 + dx, 0), x1 - min_side)
                    new_y0 = min(max(y0 + dy, 0), y1 - min_side)
                    side = min(x1 - new_x0, y1 - new_y0)
                    new_x0 = x1 - side
                    new_y0 = y1 - side
                    new_x1, new_y1 = x1, y1
                elif drag["action"] == "tr":
                    new_x1 = max(min(x1 + dx, disp_w), x0 + min_side)
                    new_y0 = min(max(y0 + dy, 0), y1 - min_side)
                    side = min(new_x1 - x0, y1 - new_y0)
                    new_x1 = x0 + side
                    new_y0 = y1 - side
                    new_x0, new_y1 = x0, y1
                elif drag["action"] == "bl":
                    new_x0 = min(max(x0 + dx, 0), x1 - min_side)
                    new_y1 = max(min(y1 + dy, disp_h), y0 + min_side)
                    side = min(x1 - new_x0, new_y1 - y0)
                    new_x0 = x1 - side
                    new_y1 = y0 + side
                    new_x1, new_y0 = x1, y0
                elif drag["action"] == "br":
                    new_x1 = max(min(x1 + dx, disp_w), x0 + min_side)
                    new_y1 = max(min(y1 + dy, disp_h), y0 + min_side)
                    side = min(new_x1 - x0, new_y1 - y0)
                    new_x1 = x0 + side
                    new_y1 = y0 + side
                    new_x0, new_y0 = x0, y0
                else:
                    return
            canvas.coords(rect, new_x0, new_y0, new_x1, new_y1)
            canvas.delete("grid")
            draw_grid(new_x0, new_y0, new_x1, new_y1)
        canvas.bind("<Motion>", set_cursor)
        canvas.bind("<ButtonPress-1>", on_press)
        canvas.bind("<B1-Motion>", on_drag)
        # Nút xác nhận
        cropped_img = {'img': None}
        def confirm_crop():
            x0, y0, x1, y1 = [int(c) for c in canvas.coords(rect)]
            # Chuyển về toạ độ gốc ảnh
            x0_img = int(x0 / scale)
            y0_img = int(y0 / scale)
            x1_img = int(x1 / scale)
            y1_img = int(y1 / scale)
            cropped = pil_image.crop((x0_img, y0_img, x1_img, y1_img))
            cropped = cropped.resize((box_size, box_size), Image.LANCZOS)
            # Bo góc logo
            radius = box_size // 4
            mask = Image.new('L', (box_size, box_size), 0)
            draw = ImageDraw.Draw(mask)
            draw.rounded_rectangle([0, 0, box_size, box_size], radius=radius, fill=255)
            cropped = cropped.convert('RGBA')
            cropped.putalpha(mask)
            cropped_img['img'] = cropped
            crop_win.destroy()
        btn = tk.Button(crop_win, text="Cắt và dùng logo", command=confirm_crop, font=("Arial", 12))
        btn.pack(pady=5)
        crop_win.grab_set()
        crop_win.wait_window()
        return cropped_img['img']

    def rounded_qr(self, img, radius=20):
        w, h = img.size
        mask = Image.new('L', (w, h), 0)
        draw = ImageDraw.Draw(mask)
        draw.rounded_rectangle([0, 0, w, h], radius=radius, fill=255)
        img = img.convert('RGBA')
        img.putalpha(mask)
        return img

    def generate_qr(self):
        data = self.entry.get()
        if not data:
            messagebox.showwarning("Lỗi", "Vui lòng nhập nội dung.")
            return

        qr = qrcode.QRCode(version=1, box_size=10, border=2)
        qr.add_data(data)
        qr.make(fit=True)
        img = qr.make_image(fill="black", back_color="white").convert('RGB')
        # Bo góc QR code
        img = self.rounded_qr(img, radius=20)

        # Nếu có logo, chèn logo vào giữa QR
        if self.logo_image:
            try:
                logo = self.logo_image
                qr_width, qr_height = img.size
                logo_size = min(qr_width, qr_height) // 4
                # Nếu logo lớn hơn, resize về logo_size (bảo vệ)
                if logo.width > logo_size or logo.height > logo_size:
                    logo = logo.resize((logo_size, logo_size), Image.LANCZOS)
                # Đảm bảo logo có alpha (bo góc)
                if logo.mode != 'RGBA':
                    logo = logo.convert('RGBA')
                pos = ((qr_width - logo.width) // 2, (qr_height - logo.height) // 2)
                img.paste(logo, pos, mask=logo)
            except Exception as e:
                messagebox.showerror("Lỗi logo", f"Không thể chèn logo: {e}")

        self.qr_image = img
        img_tk = ImageTk.PhotoImage(img.resize((200, 200)))
        self.qr_canvas.configure(image=img_tk)
        self.qr_canvas.image = img_tk

        self.save_button.config(state=tk.NORMAL)

    def save_qr(self):
        if self.qr_image:
            file_path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG files", "*.png")])
            if file_path:
                self.qr_image.save(file_path)
                messagebox.showinfo("Thành công", "Đã lưu mã QR thành công!")

if __name__ == "__main__":
    root = tk.Tk()
    app = QRCodeGenerator(root)
    root.mainloop() 