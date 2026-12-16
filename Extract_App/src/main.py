import sys
if sys.stdout is None:
    import os
    sys.stdout = open(os.devnull, 'w')
if sys.stderr is None:
    import os
    sys.stderr = open(os.devnull, 'w')

import os
from colorama import init, Fore
from tqdm import tqdm

from extractors.apk_extractor import APKExtractor
from utils.logger import setup_logger
from gui.device_selector import DeviceSelector

# Force import for PyInstaller hidden imports
import tkinter
import tkinter.ttk
import tkinter.filedialog
import tkinter.messagebox
import colorama
import androguard
import androguard.core
import androguard.core.bytecodes
import androguard.core.bytecodes.apk
import androguard.core.bytecodes.dvm
import androguard.core.analysis
import tqdm

hiddenimports = [
    'androguard.core.bytecodes.apk',
    'androguard.core.bytecodes.dvm',
    'androguard.core.analysis.analysis'
]

def main():
    init()  # Initialize coloramapyinstaller --noconfirm --clean --onefile src/main.py
    logger = setup_logger()
    
    # Chạy giao diện đồ họa
    app = DeviceSelector()
    app.run()

if __name__ == "__main__":
    main() 