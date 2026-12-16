import tkinter as tk

class UIStateManager:
    def __init__(self, widgets_dict):
        """
        Quản lý trạng thái UI và lock/unlock buttons
        :param widgets_dict: Dictionary chứa reference tới các widget cần điều khiển
        """
        self.widgets = widgets_dict
        
        # State flags
        self.rebooting_all = False
        self.installing_all = False
        self.pinging_all = False
        self.launching_all = False
        self.connected_ip = None
        self.apk_valid = False
        self.is_connecting = False

    def update_ui_state(self):
        """Logic cập nhật trạng thái các nút dựa trên tiến trình đang chạy"""
        any_batch = (self.rebooting_all or self.installing_all or 
                     self.pinging_all or self.launching_all)
        
        # 1. Các nút thao tác với danh sách (Khóa khi có bất kỳ tiến trình hàng loạt nào)
        list_state = tk.DISABLED if any_batch else tk.NORMAL
        self._set_widgets_state([
            'btn_delete', 'btn_add', 'btn_import',
            'select_all_cb', 'btn_browse', 'ip_entry', 'apk_entry'
        ], list_state)
        
        # 2. Các nút hàng loạt (Chỉ sử dụng được 1 nút 1 thời điểm, nút đang chạy thì để NORMAL để có thể 'Dừng')
        self._update_batch_buttons(any_batch)
        
        # 3. Các nút ở Layout giữa
        self._update_middle_buttons()

    def _set_widgets_state(self, widget_names, state):
        """Helper to set multiple widgets state"""
        for name in widget_names:
            if name in self.widgets and self.widgets[name]:
                try:
                    self.widgets[name].config(state=state)
                except Exception:
                    pass

    def _update_batch_buttons(self, any_batch):
        """Cập nhật trạng thái các nút Batch"""
        # Trạng thái cho từng loại batch
        states = {
            'reboot': self.rebooting_all,
            'install': self.installing_all,
            'ping': self.pinging_all,
            'launch': self.launching_all
        }
        
        batch_mapping = {
            'reboot': ('btn_reboot_all', 'Reboot danh sách IP', 'Dừng Reboot'),
            'install': ('btn_install_all', 'Cài APK danh sách IP', 'Dừng Cài'),
            'ping': ('btn_ping_all', 'Ping danh sách IP', 'Dừng Ping'),
            'launch': ('btn_launch_all', 'Bật App danh sách IP', 'Dừng Bật')
        }

        for btype, (widget_name, start_text, stop_text) in batch_mapping.items():
            is_active = states[btype]
            if not any_batch:
                state = tk.NORMAL
                if btype == 'install' and not self.apk_valid:
                    state = tk.DISABLED
                self._set_widgets_state([widget_name], state)
                if widget_name in self.widgets and self.widgets[widget_name]:
                    self.widgets[widget_name].config(text=start_text)
            else:
                state = tk.NORMAL if is_active else tk.DISABLED
                self._set_widgets_state([widget_name], state)
                if widget_name in self.widgets and self.widgets[widget_name]:
                    if is_active:
                        self.widgets[widget_name].config(text=stop_text)
                    else:
                        self.widgets[widget_name].config(text=start_text)

    def _update_middle_buttons(self):
        """Cập nhật trạng thái các nút ở Panel giữa"""
        middle_buttons = [
            'connect_btn', 'install_btn', 'view_screen_btn', 
            'open_app_btn', 'reboot_btn', 'pin_btn'
        ]
        
        # Mặc định là NORMAL
        self._set_widgets_state(middle_buttons, tk.NORMAL)

        # Khóa các nút thao tác nếu chưa có IP kết nối
        if not self.connected_ip:
            self._set_widgets_state(['install_btn', 'view_screen_btn', 'open_app_btn', 'reboot_btn', 'pin_btn'], tk.DISABLED)

        # Khóa nút Kết nối nếu đang trong quá trình kết nối
        if self.is_connecting:
            self._set_widgets_state(['connect_btn'], tk.DISABLED)

        # Kiểm tra APK valid cho nút Cài đặt
        if not self.apk_valid:
            self._set_widgets_state(['install_btn'], tk.DISABLED)
            
        if self.rebooting_all or self.launching_all:
            # Khóa toàn bộ panel giữa
            self._set_widgets_state(middle_buttons, tk.DISABLED)
            
        elif self.installing_all:
            # Khóa Cài đặt, Bật App, Reboot
            self._set_widgets_state(['install_btn', 'open_app_btn', 'reboot_btn'], tk.DISABLED)
            # Nút "Kết nối" (Ngắt kết nối) chỉ mở khi đã có IP để cho phép Skip
            connect_state = tk.NORMAL if self.connected_ip else tk.DISABLED
            self._set_widgets_state(['connect_btn'], connect_state)
            
        elif self.pinging_all:
            # Chỉ khóa Xem màn
            self._set_widgets_state(['view_screen_btn'], tk.DISABLED)
            # Nút Kết nối/Ngắt kết nối luôn mở và hiển thị "Ngắt kết nối tất cả"
            self._set_widgets_state(['connect_btn'], tk.NORMAL)
            if 'connect_btn' in self.widgets and self.widgets['connect_btn']:
                self.widgets['connect_btn'].config(text="Ngắt kết nối")
            # Các nút reboot, bật app, pin luôn mở khi ping hàng loạt (để thao tác với device đang kết nối)
            self._set_widgets_state(['open_app_btn', 'reboot_btn', 'pin_btn'], tk.NORMAL)

    def set_batch_state(self, batch_type, is_running):
        """Thiết lập trạng thái cho một tiến trình batch"""
        if batch_type == 'install':
            self.installing_all = is_running
        elif batch_type == 'reboot':
            self.rebooting_all = is_running
        elif batch_type == 'ping':
            self.pinging_all = is_running
        elif batch_type == 'launch':
            self.launching_all = is_running
        
        self.update_ui_state()
        
        # Reset connect button text when batch ping stops
        if batch_type == 'ping' and not is_running:
            if 'connect_btn' in self.widgets and self.widgets['connect_btn']:
                self.widgets['connect_btn'].config(text="Ngắt kết nối" if self.connected_ip else "Kết nối")

    def set_connected_ip(self, ip):
        """Cập nhật IP đang kết nối"""
        self.connected_ip = ip
        self.update_ui_state()
        # Update connect button text
        if 'connect_btn' in self.widgets and self.widgets['connect_btn']:
            if self.pinging_all:
                self.widgets['connect_btn'].config(text="Ngắt kết nối")
            else:
                self.widgets['connect_btn'].config(text="Ngắt kết nối" if ip else "Kết nối")

    def set_apk_valid(self, is_valid):
        """Cập nhật trạng thái hợp lệ của file APK"""
        self.apk_valid = is_valid
        self.update_ui_state()

    def set_connecting(self, connecting):
        """Cập nhật trạng thái đang kết nối"""
        self.is_connecting = connecting
        self.update_ui_state()
