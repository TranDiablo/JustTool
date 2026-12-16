import threading

class ConnectionThread(threading.Thread):
    def __init__(self, adb_manager, ip, callback_success, callback_fail):
        super().__init__()
        self.adb_manager = adb_manager
        self.ip = ip
        self.callback_success = callback_success
        self.callback_fail = callback_fail
        self.daemon = True

    def run(self):
        success, message = self.adb_manager.connect_device(self.ip)
        if success:
            self.callback_success(self.ip, message)
        else:
            self.callback_fail(self.ip, message)
