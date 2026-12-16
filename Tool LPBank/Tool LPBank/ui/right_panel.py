import tkinter as tk
from config import COLORS, PATHS

class RightPanel(tk.Frame):
    def __init__(self, parent, callbacks):
        super().__init__(parent, bd=2, relief=tk.SOLID, width=340, bg=COLORS["main_bg"])
        self.callbacks = callbacks # on_clear_note
        self.setup_ui()

    def setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=0)  # logo
        self.grid_rowconfigure(1, weight=0)  # PIN display
        self.grid_rowconfigure(2, weight=0)  # NOTE title
        self.grid_rowconfigure(3, weight=1)  # notepad
        self.grid_rowconfigure(4, weight=0)  # bottom bar
        self.grid_propagate(False)

        # Logo
        self.logo_canvas = tk.Canvas(self, bg=COLORS["main_bg"], highlightthickness=0, height=120)
        self.logo_canvas.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 5))
        
        # Logo State
        self._logo_raw = None
        self._logo_tk_raw = None
        self._logo_tk = None
        self._logo_path = self._find_logo()
        
        self.logo_canvas.bind("<Configure>", self._on_logo_resize)

        # PIN display
        self.pin_container = tk.Frame(self, bg=COLORS["secondary_bg"], bd=2, relief="solid")
        self.pin_container.grid(row=1, column=0, padx=10, pady=(5, 5), sticky="ew")
        
        tk.Label(self.pin_container, text="MÃ PIN THIẾT BỊ", font=("Arial", 9, "bold"), bg=COLORS["secondary_bg"], fg=COLORS["text_gray"]).pack(pady=(5, 0))
        self.pin_display_label = tk.Label(self.pin_container, text="----", font=("Arial", 48, "bold"), bg=COLORS["secondary_bg"], fg=COLORS["theme_color"])
        self.pin_display_label.pack(pady=(0, 5))

        # NOTE
        tk.Label(self, text="GHI CHÚ", font=("Arial", 10, "bold"), bg=COLORS["main_bg"], fg=COLORS["text_white"]).grid(row=2, column=0, padx=10, pady=(5, 2), sticky="w")
        
        self.note_textbox = tk.Text(self, bg=COLORS["secondary_bg"], fg=COLORS["text_white"], insertbackground=COLORS["text_white"], 
                                   relief="solid", bd=2, font=("Arial", 10), highlightbackground=COLORS["theme_color"], 
                                   highlightcolor=COLORS["theme_color"], highlightthickness=2, wrap="word", undo=True)
        self.note_textbox.grid(row=3, column=0, padx=10, pady=0, sticky="nsew")

        # Bottom Bar
        self.bottom_bar = tk.Frame(self, bg=COLORS["main_bg"])
        self.bottom_bar.grid(row=4, column=0, padx=10, pady=(4, 8), sticky="ew")
        self.bottom_bar.grid_columnconfigure(0, weight=1)

        tk.Label(self.bottom_bar, text="Ghi chú không lưu khi thoát", font=("Arial", 8, "italic"), bg=COLORS["main_bg"], fg=COLORS["text_gray"]).grid(row=0, column=0, sticky="w")
        tk.Button(self.bottom_bar, text="Xóa ghi chú", command=self.clear_note, bg=COLORS["button_bg"], fg=COLORS["text_white"], 
                  relief="solid", bd=1, font=("Arial", 8, "bold")).grid(row=0, column=1, padx=(5, 0), sticky="e")

    def _find_logo(self):
        import os
        from config import resource_path
        paths = [
            resource_path("logo.png"),
            resource_path("logo.jpg"),
            resource_path("logo.gif"),
            os.path.join(os.getcwd(), "logo.png"),
            "logo.png"
        ]
        for p in paths:
            if os.path.exists(p):
                return p
        return None

    def _on_logo_resize(self, event):
        w, h = event.width, event.height
        self.logo_canvas.delete("all")
        if w <= 1 or h <= 1: return

        if self._logo_path:
            try:
                from PIL import Image, ImageTk
                if self._logo_raw is None:
                    self._logo_raw = Image.open(self._logo_path)
                
                img = self._logo_raw.copy()
                ratio = min(w / img.width, h / img.height)
                new_w = max(1, int(img.width * ratio))
                new_h = max(1, int(img.height * ratio))
                img = img.resize((new_w, new_h), Image.LANCZOS)
                
                self._logo_tk = ImageTk.PhotoImage(img)
                self.logo_canvas.config(height=new_h)
                self.logo_canvas.create_image(w // 2, new_h // 2, anchor="center", image=self._logo_tk)
                return
            except Exception:
                # Fallback to standard Tkinter PhotoImage
                try:
                    if self._logo_tk_raw is None:
                        self._logo_tk_raw = tk.PhotoImage(file=self._logo_path)
                    
                    orig_w = self._logo_tk_raw.width()
                    orig_h = self._logo_tk_raw.height()
                    scale = max(1, orig_w // w, orig_h // h)
                    
                    if scale > 1:
                        self._logo_tk = self._logo_tk_raw.subsample(scale, scale)
                    else:
                        self._logo_tk = self._logo_tk_raw
                        
                    self.logo_canvas.config(height=self._logo_tk.height())
                    self.logo_canvas.create_image(w // 2, self._logo_tk.height() // 2, anchor="center", image=self._logo_tk)
                    return
                except Exception:
                    pass

        # Placeholder fallback
        self.logo_canvas.config(height=80)
        self.logo_canvas.create_rectangle(2, 2, w - 2, 78, outline=COLORS["theme_color"], width=2, fill=COLORS["secondary_bg"])
        self.logo_canvas.create_text(w // 2, 40, text="[ LOGO ]\nĐặt file logo.png vào thư mục",
                                     fill=COLORS["theme_color"], font=("Arial", 10, "bold"), justify="center")

    def update_pin(self, pin):
        self.pin_display_label.config(text=pin)

    def clear_note(self):
        self.note_textbox.delete(1.0, tk.END)
