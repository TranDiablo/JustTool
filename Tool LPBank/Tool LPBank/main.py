import tkinter as tk
import sys
import os

# Add the current directory to sys.path to allow absolute imports within the package
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ui.main_window import MainWindow
from utils.resources import set_application_icon

def main():
    root = tk.Tk()
    
    # Set icon
    set_application_icon(root)
    
    # Start Application
    app = MainWindow(root)
    
    root.mainloop()

if __name__ == "__main__":
    main()
