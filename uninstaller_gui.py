import sys
import subprocess
import os
import platform
import shutil

# Auto-install python3-tk on Linux if missing
if platform.system() == "Linux":
    try:
        import tkinter  # noqa: F401
    except ImportError:
        print("Tkinter not found. Installing python3-tk...")
        try:
            subprocess.check_call(["sudo", "apt", "update"])
            subprocess.check_call(["sudo", "apt", "install", "-y", "python3-tk"])
            print("python3-tk installed successfully.")
        except Exception as e:
            print(f"Failed to install python3-tk: {e}")
            print("Run manually: sudo apt install python3-tk")
            sys.exit(1)

import tkinter as tk
from tkinter import ttk, filedialog, messagebox

class UninstallerWizard(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("MB Tool Uninstaller")
        self.geometry("600x350")
        self.resizable(False, False)

        ttk.Label(self, text="MB Tool Uninstaller", font=("Helvetica", 18, "bold")).pack(pady=30)

        ttk.Label(self, text="This will completely remove MB Tool.\nThe selected folder will be deleted.", 
                  justify="center").pack(pady=10)

        path_frame = ttk.Frame(self)
        path_frame.pack(pady=20, padx=50, fill="x")

        self.install_dir = tk.StringVar(value=r"C:\mb-tool" if platform.system() == "Windows" else "/usr/local/bin")
        ttk.Entry(path_frame, textvariable=self.install_dir, width=60).pack(side="left", expand=True, fill="x")
        ttk.Button(path_frame, text="Browse...", command=self.browse_dir).pack(side="right", padx=(10,0))

        btn_frame = ttk.Frame(self)
        btn_frame.pack(pady=40)

        ttk.Button(btn_frame, text="Uninstall", command=self.uninstall, width=15).pack(side="left", padx=20)
        ttk.Button(btn_frame, text="Cancel", command=self.destroy, width=15).pack(side="left", padx=20)

    def browse_dir(self):
        dir_path = filedialog.askdirectory(initialdir=self.install_dir.get())
        if dir_path:
            self.install_dir.set(dir_path)

    def uninstall(self):
        dir_path = self.install_dir.get().strip()
        if not dir_path:
            messagebox.showerror("Error", "Please select a folder.")
            return
        if not os.path.exists(dir_path):
            messagebox.showerror("Error", "Selected folder does not exist.")
            return
        if messagebox.askyesno("Confirm Uninstall", 
                               f"Permanently delete this folder?\n\n{dir_path}\n\nThis action cannot be undone."):
            try:
                shutil.rmtree(dir_path)
                messagebox.showinfo("Success", 
                                    f"MB Tool uninstalled successfully.\n\nFolder deleted:\n{dir_path}\n\nRestart your terminal or PC to clear PATH entry.")
                self.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete folder:\n{str(e)}")

if __name__ == "__main__":
    app = UninstallerWizard()
    app.mainloop()