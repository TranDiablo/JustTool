import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import subprocess
import threading
import shutil

VERSION = "1.0.0"

class APKSplitTransfer:
    def __init__(self, root):
        self.root = root
        self.root.title(f"APK Split Transfer Tool v{VERSION}")
        self.root.geometry("1000x600")  # Increased window size
        
        # Variables
        self.apk_path = tk.StringVar()
        self.device_ip = tk.StringVar()
        self.is_connected = False
        self.temp_dir = "temp_split_files"
        self.select_all_var = tk.BooleanVar()
        
        # Create temp directory if not exists
        if not os.path.exists(self.temp_dir):
            os.makedirs(self.temp_dir)
        
        # Create main container
        self.main_container = ttk.PanedWindow(root, orient=tk.HORIZONTAL)
        self.main_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Left frame for controls
        self.left_frame = ttk.Frame(self.main_container)
        self.main_container.add(self.left_frame, weight=60)
        
        # Right frame for terminal
        self.right_frame = ttk.LabelFrame(self.main_container, text="Terminal Output")
        self.main_container.add(self.right_frame, weight=40)
        
        # Terminal text widget with Cursor-like colors
        self.terminal = tk.Text(self.right_frame, wrap=tk.WORD, 
                              bg='#1E1E1E',  # Dark background like Cursor
                              fg='#D4D4D4',  # Light gray text
                              insertbackground='white',
                              font=('Consolas', 10))
        self.terminal.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.terminal.config(state=tk.DISABLED)  # Make it read-only
        
        # Configure terminal tags for different colors
        self.terminal.tag_configure("command", foreground="#569CD6")  # Blue for commands
        self.terminal.tag_configure("error", foreground="#F14C4C")    # Red for errors
        self.terminal.tag_configure("success", foreground="#6A9955")  # Green for success
        self.terminal.tag_configure("info", foreground="#CE9178")     # Orange for info
        self.terminal.tag_configure("timestamp", foreground="#608B4E") # Darker green for timestamp
        
        # Terminal scrollbar
        terminal_scrollbar = ttk.Scrollbar(self.right_frame, orient="vertical", 
                                         command=self.terminal.yview)
        terminal_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.terminal.configure(yscrollcommand=terminal_scrollbar.set)
        
        self.create_widgets()
        
    def create_widgets(self):
        # File Selection
        file_frame = ttk.LabelFrame(self.left_frame, text="File Selection", padding=10)
        file_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Entry(file_frame, textvariable=self.apk_path, width=50).pack(side="left", padx=5)
        ttk.Button(file_frame, text="Choose APK", command=self.choose_file).pack(side="left", padx=5)
        
        # Connection
        conn_frame = ttk.LabelFrame(self.left_frame, text="Device Connection", padding=10)
        conn_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(conn_frame, text="Device IP:").pack(side="left", padx=5)
        ttk.Entry(conn_frame, textvariable=self.device_ip, width=20).pack(side="left", padx=5)
        self.connect_btn = ttk.Button(conn_frame, text="Connect", command=self.toggle_connection)
        self.connect_btn.pack(side="left", padx=5)
        
        # Actions
        action_frame = ttk.Frame(self.left_frame)
        action_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Button(action_frame, text="Split", command=self.split_file).pack(side="left", padx=5)
        ttk.Button(action_frame, text="Transfer", command=self.transfer_files).pack(side="left", padx=5)
        ttk.Button(action_frame, text="Merge", command=self.merge_files).pack(side="left", padx=5)
        
        # File List
        list_frame = ttk.LabelFrame(self.left_frame, text="Split Files", padding=10)
        list_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Select All Checkbox
        ttk.Checkbutton(list_frame, text="Select All", variable=self.select_all_var, 
                       command=self.toggle_select_all).pack(anchor="w")
        
        # Listbox with Scrollbar
        self.listbox = tk.Listbox(list_frame, selectmode="multiple", width=50)
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.listbox.yview)
        self.listbox.configure(yscrollcommand=scrollbar.set)
        
        self.listbox.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
    def choose_file(self):
        filename = filedialog.askopenfilename(filetypes=[("APK files", "*.apk")])
        if filename:
            self.apk_path.set(filename)
            
    def update_terminal(self, text, type="output"):
        """Update terminal with new text"""
        self.terminal.config(state=tk.NORMAL)
        
        # Add timestamp
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.terminal.insert(tk.END, f"\n[{timestamp}] ")
        self.terminal.tag_add("timestamp", "end-10c", "end-1c")
        
        # Format based on type
        if type == "command":
            self.terminal.insert(tk.END, "$ ")
            self.terminal.tag_add("command", "end-2c", "end-1c")
            self.terminal.insert(tk.END, text)
            self.terminal.tag_add("command", "end-{}c".format(len(text)), "end-1c")
        elif type == "error":
            self.terminal.insert(tk.END, "Error: " + text)
            self.terminal.tag_add("error", "end-{}c".format(len(text) + 7), "end-1c")
        elif type == "success":
            self.terminal.insert(tk.END, "✓ " + text)
            self.terminal.tag_add("success", "end-{}c".format(len(text) + 2), "end-1c")
        else:  # normal output
            self.terminal.insert(tk.END, text)
            self.terminal.tag_add("info", "end-{}c".format(len(text)), "end-1c")
            
        self.terminal.see(tk.END)
        self.terminal.config(state=tk.DISABLED)

    def toggle_connection(self):
        if not self.is_connected:
            ip = self.device_ip.get()
            if not ip:
                messagebox.showerror("Error", "Please enter device IP address")
                return
                
            try:
                # Kill existing ADB server and start new one
                self.update_terminal("adb kill-server", "command")
                subprocess.run(['adb', 'kill-server'], check=True)
                self.update_terminal("adb start-server", "command")
                subprocess.run(['adb', 'start-server'], check=True)
                
                # Disconnect all existing connections first
                self.update_terminal("adb disconnect", "command")
                subprocess.run(['adb', 'disconnect'], check=True)
                
                # Connect to device
                connect_cmd = f"adb connect {ip}"
                self.update_terminal(connect_cmd, "command")
                result = subprocess.run(['adb', 'connect', ip], 
                                     capture_output=True, text=True, check=True)
                
                if "connected" in result.stdout.lower():
                    self.is_connected = True
                    self.connect_btn.configure(text="Disconnect")
                    self.update_terminal(result.stdout.strip())
                    self.update_terminal(f"Successfully connected to {ip}", "success")
                else:
                    self.update_terminal(f"Failed to connect to {ip}", "error")
                    messagebox.showerror("Error", "Failed to connect to device")
            except subprocess.CalledProcessError as e:
                self.update_terminal(str(e), "error")
                messagebox.showerror("Error", f"Connection failed: {str(e)}")
        else:
            try:
                self.update_terminal("adb disconnect", "command")
                subprocess.run(['adb', 'disconnect'], check=True)
                self.is_connected = False
                self.connect_btn.configure(text="Connect")
                self.update_terminal("Successfully disconnected", "success")
                messagebox.showinfo("Success", "Disconnected from device")
            except subprocess.CalledProcessError as e:
                self.update_terminal(str(e), "error")
                messagebox.showerror("Error", f"Disconnection failed: {str(e)}")
                
    def split_file(self):
        apk_path = self.apk_path.get()
        if not apk_path:
            messagebox.showerror("Error", "Please select an APK file first")
            return
            
        # Clear existing files in temp directory
        self.update_terminal(f"\nSplitting file: {os.path.basename(apk_path)}")
        for file in os.listdir(self.temp_dir):
            os.remove(os.path.join(self.temp_dir, file))
            
        # Clear listbox
        self.listbox.delete(0, tk.END)
        
        try:
            # Split file into 40MB chunks
            chunk_size = 20 * 1024 * 1024  # 40MB in bytes
            file_number = 1
            total_size = os.path.getsize(apk_path)
            processed_size = 0
            
            base_name = os.path.basename(apk_path)
            self.update_terminal(f"Splitting {base_name} into {chunk_size/(1024*1024)}MB chunks", "command")
            
            with open(apk_path, 'rb') as f:
                while True:
                    chunk = f.read(chunk_size)
                    if not chunk:
                        break
                        
                    output_file = os.path.join(self.temp_dir, 
                                             f"{base_name}.part{file_number:03d}")
                    with open(output_file, 'wb') as chunk_file:
                        chunk_file.write(chunk)
                    
                    # Update progress
                    processed_size += len(chunk)
                    progress = (processed_size / total_size) * 100
                    self.update_terminal(f"[{progress:.1f}%] Created {os.path.basename(output_file)}")
                    
                    # Add to listbox
                    self.listbox.insert(tk.END, os.path.basename(output_file))
                    file_number += 1
                    
            self.update_terminal(f"Split complete: {file_number-1} parts created", "success")
            messagebox.showinfo("Success", "File split complete")
        except Exception as e:
            self.update_terminal(f"Error splitting file: {str(e)}", type="error")
            messagebox.showerror("Error", f"Failed to split file: {str(e)}")
            
    def toggle_select_all(self):
        if self.select_all_var.get():
            self.listbox.select_set(0, tk.END)
        else:
            self.listbox.selection_clear(0, tk.END)
            
    def transfer_files(self):
        if not self.is_connected:
            messagebox.showerror("Error", "Please connect to a device first")
            return
            
        selected_indices = self.listbox.curselection()
        if not selected_indices:
            messagebox.showerror("Error", "Please select files to transfer")
            return
            
        def transfer():
            try:
                # Xóa thư mục afksplit nếu có
                rm_cmd = "adb shell rm -rf /sdcard/Download/afksplit"
                self.update_terminal(rm_cmd, "command")
                subprocess.run(['adb', 'shell', 'rm', '-rf', '/sdcard/Download/afksplit'], check=True)
                
                # Tạo lại thư mục afksplit
                mkdir_cmd = "adb shell mkdir -p /sdcard/Download/afksplit"
                self.update_terminal(mkdir_cmd, "command")
                subprocess.run(['adb', 'shell', 'mkdir', '-p', '/sdcard/Download/afksplit'],
                             check=True)
                
                # Transfer selected files with progress
                total_files = len(selected_indices)
                for idx, index in enumerate(selected_indices, 1):
                    filename = self.listbox.get(index)
                    local_path = os.path.join(self.temp_dir, filename)
                    
                    # Push file to device
                    push_cmd = f"adb push {local_path} /sdcard/Download/afksplit/{filename}"
                    percent = (idx / total_files) * 100
                    self.update_terminal(f"{push_cmd}  [{percent:.1f}%]", "command")
                    try:
                        result = subprocess.run(['adb', 'push', local_path, 
                                            f'/sdcard/Download/afksplit/{filename}'],
                                            capture_output=True, text=True, check=True)
                        self.update_terminal(result.stdout.strip())
                    except subprocess.CalledProcessError as e:
                        self.update_terminal(f"Transfer error: {str(e)}", type="error")
                        if e.stderr:
                            self.update_terminal(e.stderr.strip(), type="error")
                        messagebox.showerror("Error", f"Transfer failed: {str(e)}")
                        return
                self.update_terminal("All files transferred successfully", "success")
                messagebox.showinfo("Success", "Files transferred successfully to /sdcard/Download/afksplit/")
            except subprocess.CalledProcessError as e:
                self.update_terminal(f"Transfer error: {str(e)}", type="error")
                if hasattr(e, 'stderr') and e.stderr:
                    self.update_terminal(e.stderr.strip(), type="error")
                messagebox.showerror("Error", f"Transfer failed: {str(e)}")
            except Exception as e:
                self.update_terminal(f"An error occurred: {str(e)}", type="error")
                messagebox.showerror("Error", f"An error occurred: {str(e)}")
        
        # Run transfer in a separate thread
        thread = threading.Thread(target=transfer)
        thread.start()
        
    def merge_files(self):
        if not self.is_connected:
            messagebox.showerror("Error", "Please connect to a device first")
            return
            
        if not self.apk_path.get():
            messagebox.showerror("Error", "Please select an APK file first")
            return
            
        def merge():
            try:
                base_apk_name = os.path.basename(self.apk_path.get())
                
                # Check if split files exist
                check_cmd = f"ls /sdcard/Download/afksplit/{base_apk_name}.part* 2>/dev/null || echo 'NOT_FOUND'"
                self.update_terminal(f"adb shell {check_cmd}", "command")
                result = subprocess.run(['adb', 'shell', check_cmd],
                                     capture_output=True, text=True, check=True)
                
                if "NOT_FOUND" in result.stdout:
                    self.update_terminal("No split files found in /sdcard/Download/afksplit/", "error")
                    messagebox.showerror("Error", "No split files found")
                    return
                
                # Xóa file apk đích nếu có
                rm_apk_cmd = f"adb shell rm -f /sdcard/Download/{base_apk_name}"
                self.update_terminal(rm_apk_cmd, "command")
                subprocess.run(['adb', 'shell', 'rm', '-f', f'/sdcard/Download/{base_apk_name}'], check=True)
                
                # Merge files
                cat_command = f"cat /sdcard/Download/afksplit/{base_apk_name}.part* > /sdcard/Download/{base_apk_name}"
                self.update_terminal(f"adb shell {cat_command}", "command")
                subprocess.run(['adb', 'shell', cat_command], check=True)
                
                # Verify merged file exists
                verify_cmd = f"ls /sdcard/Download/{base_apk_name} 2>/dev/null || echo 'NOT_FOUND'"
                self.update_terminal(f"adb shell {verify_cmd}", "command")
                result = subprocess.run(['adb', 'shell', verify_cmd],
                                     capture_output=True, text=True, check=True)
                
                if "NOT_FOUND" in result.stdout:
                    self.update_terminal("Failed to create merged file", "error")
                    messagebox.showerror("Error", "Failed to create merged file")
                    return
                
                # Clean up split files
                cleanup_cmd = f"rm -rf /sdcard/Download/afksplit/{base_apk_name}.part*"
                self.update_terminal(f"adb shell {cleanup_cmd}", "command")
                subprocess.run(['adb', 'shell', cleanup_cmd], check=True)
                
                self.update_terminal(f"Files merged successfully to /sdcard/Download/{base_apk_name}", "success")
                messagebox.showinfo("Success", f"Files merged successfully\nLocation: /sdcard/Download/{base_apk_name}")
                
            except subprocess.CalledProcessError as e:
                error_msg = f"Merge failed: {str(e)}"
                self.update_terminal(error_msg, type="error")
                messagebox.showerror("Error", error_msg)
            except Exception as e:
                error_msg = f"An error occurred: {str(e)}"
                self.update_terminal(error_msg, type="error")
                messagebox.showerror("Error", error_msg)
        
        # Run merge in a separate thread
        thread = threading.Thread(target=merge)
        thread.start()
        
    def __del__(self):
        # Cleanup temp directory on exit
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)

if __name__ == "__main__":
    root = tk.Tk()
    app = APKSplitTransfer(root)
    root.mainloop() 