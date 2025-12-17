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
import ctypes
from ctypes import wintypes, windll

def resource_path(relative_path):
    if getattr(sys, 'frozen', False):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(__file__)
    return os.path.join(base_path, relative_path)

class InstallerWizard(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("MB Tool Installer")
        self.geometry("600x400")
        self.resizable(False, False)

        self.install_dir = tk.StringVar()
        self.system = platform.system()

        if self.system == "Windows":
            self.install_dir.set(r"C:\mb-tool")
        else:
            self.install_dir.set("/usr/local/bin")

        self.container = ttk.Frame(self)
        self.container.pack(fill="both", expand=True)

        self.frames = {}
        for F in (WelcomePage, PathPage, InstallPage, FinishPage):
            page_name = F.__name__
            frame = F(parent=self.container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("WelcomePage")

    def show_frame(self, page_name):
        frame = self.frames[page_name]
        frame.tkraise()

class WelcomePage(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        ttk.Label(self, text="Welcome to MB Tool Installer", font=("Helvetica", 16)).pack(pady=40)
        ttk.Label(self, text="This wizard will install the 'mb' command globally.\nIt will also install Git if missing.").pack(pady=20)

        btn_frame = ttk.Frame(self)
        btn_frame.pack(side="bottom", fill="x", pady=20)
        ttk.Button(btn_frame, text="Next >", command=lambda: controller.show_frame("PathPage")).pack(side="right", padx=20)

class PathPage(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        ttk.Label(self, text="Select Installation Directory", font=("Helvetica", 16)).pack(pady=20)
        ttk.Label(self, text="The 'mb' command will be placed here and added to PATH.").pack(pady=10)

        entry_frame = ttk.Frame(self)
        entry_frame.pack(pady=20, fill="x", padx=50)
        ttk.Entry(entry_frame, textvariable=controller.install_dir, width=50).pack(side="left", expand=True, fill="x")
        ttk.Button(entry_frame, text="Browse...", command=self.browse_dir).pack(side="right", padx=10)

        btn_frame = ttk.Frame(self)
        btn_frame.pack(side="bottom", fill="x", pady=20)
        ttk.Button(btn_frame, text="< Back", command=lambda: controller.show_frame("WelcomePage")).pack(side="left", padx=20)
        ttk.Button(btn_frame, text="Next >", command=lambda: controller.show_frame("InstallPage")).pack(side="right", padx=20)

    def browse_dir(self):
        dir_path = filedialog.askdirectory(initialdir=app.install_dir.get())
        if dir_path:
            app.install_dir.set(dir_path)

class InstallPage(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        ttk.Label(self, text="Installing...", font=("Helvetica", 16)).pack(pady=40)

        self.progress = ttk.Progressbar(self, mode="indeterminate")
        self.progress.pack(pady=20, fill="x", padx=50)
        self.progress.start()

        self.status = ttk.Label(self, text="Starting installation...")
        self.status.pack(pady=10)

        self.controller = controller
        self.after(500, self.perform_install)

    def perform_install(self):
        try:
            install_dir = app.install_dir.get()
            os.makedirs(install_dir, exist_ok=True)

            self.status.config(text="Copying mb...")
            mb_source = resource_path("mb.py")
            mb_target = os.path.join(install_dir, "mb" if app.system != "Windows" else "mb.py")
            shutil.copy(mb_source, mb_target)

            if app.system != "Windows":
                os.chmod(mb_target, 0o755)

            if app.system == "Windows":
                bat_path = os.path.join(install_dir, "mb.bat")
                with open(bat_path, "w", encoding="utf-8") as f:
                    f.write('@echo off\npython "%~dp0mb.py" %* || python3 "%~dp0mb.py" %*\n')

            self.status.config(text="Checking Git...")
            if shutil.which("git") is None:
                self.status.config(text="Git missing. Installing...")
                if app.system == "Windows":
                    git_url = "https://github.com/git-for-windows/git/releases/download/v2.52.0.windows.1/Git-2.52.0-64-bit.exe"
                    installer_path = os.path.join(os.getenv("TEMP"), "git-installer.exe")
                    subprocess.run(["powershell", f"-Command Invoke-WebRequest '{git_url}' -OutFile '{installer_path}'"], shell=True)
                    subprocess.run([installer_path, "/VERYSILENT", "/NORESTART"])
                    os.remove(installer_path)
                elif app.system == "Darwin":
                    if shutil.which("brew") is None:
                        subprocess.run('/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"', shell=True)
                    subprocess.run(["brew", "install", "git"])
                elif app.system == "Linux":
                    subprocess.run("sudo apt update && sudo apt install -y git", shell=True)
            else:
                self.status.config(text="Git already installed. Skipping.")

            self.status.config(text="Adding to PATH...")
            if app.system == "Windows":
                try:
                    import winreg
                    key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                                         r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment",
                                         0, winreg.KEY_READ | winreg.KEY_SET_VALUE)
                    current_path, _ = winreg.QueryValueEx(key, "Path")
                    if install_dir not in current_path:
                        new_path = current_path.rstrip(";") + ";" + install_dir
                        winreg.SetValueEx(key, "Path", 0, winreg.REG_EXPAND_SZ, new_path)
                    winreg.CloseKey(key)
                except Exception:
                    messagebox.showwarning("PATH", "Run as Administrator for system PATH. Falling back to user PATH.")
                    subprocess.run(f'setx PATH "%PATH%;{install_dir}"', shell=True)
            else:
                rc_file = os.path.expanduser("~/.zshrc" if app.system == "Darwin" else "~/.bashrc")
                path_line = f'export PATH="{install_dir}:$PATH"'
                with open(rc_file, "a", encoding="utf-8") as f:
                    if path_line not in open(rc_file, encoding="utf-8").read():
                        f.write("\n" + path_line + "\n")

            self.progress.stop()
            self.controller.show_frame("FinishPage")
        except Exception as e:
            messagebox.showerror("Error", str(e))
            self.progress.stop()

class FinishPage(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        ttk.Label(self, text="Installation Complete!", font=("Helvetica", 16, "bold")).pack(pady=60)
        ttk.Label(self, text="The 'mb' command is now available.\nOpen a new terminal and type 'mb' to test.\n(Restart terminal/PC if needed)").pack(pady=20)

        btn_frame = ttk.Frame(self)
        btn_frame.pack(pady=20)
        ttk.Button(btn_frame, text="Uninstall Now", command=self.uninstall).pack(side="left", padx=10)
        ttk.Button(btn_frame, text="Create Uninstall Shortcut", command=self.create_uninstaller).pack(side="left", padx=10)
        ttk.Button(btn_frame, text="Close", command=controller.destroy).pack(side="left", padx=10)

    def uninstall(self):
        if messagebox.askyesno("Uninstall", f"Delete folder:\n{app.install_dir.get()}\nand remove from PATH?"):
            try:
                shutil.rmtree(app.install_dir.get())
                messagebox.showinfo("Uninstalled", "Folder deleted. Restart PC to clear PATH.")
                app.destroy()
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def create_uninstaller(self):
        try:
            buf = ctypes.create_unicode_buffer(wintypes.MAX_PATH)
            windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf)
            desktop = buf.value

            uninstall_script = f'''@echo off
echo Uninstalling MB Tool...
if exist "{app.install_dir.get()}" rmdir /s /q "{app.install_dir.get()}"
echo Done.
pause'''
            
            uninstall_path = os.path.join(desktop, "Uninstall_MB_Tool.bat")
            with open(uninstall_path, "w", encoding="utf-8") as f:
                f.write(uninstall_script)
            
            messagebox.showinfo("Success", f"Uninstaller created on Desktop:\n{uninstall_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed: {str(e)}")

if __name__ == "__main__":
    app = InstallerWizard()
    app.mainloop()