import ctypes
import os
import subprocess
import sys
import tkinter as tk
from tkinter import filedialog, messagebox

APP_DIR = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "NorthVPN")
CONFIG_DIR = os.path.join(APP_DIR, "configs")
os.makedirs(CONFIG_DIR, exist_ok=True)

def admin():
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False

def elevate():
    args = subprocess.list2cmdline(sys.argv)
    ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, args, None, 1)
    raise SystemExit

def wireguard_exe():
    roots = [os.environ.get("ProgramFiles", r"C:\Program Files"),
             os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")]
    for root in roots:
        p = os.path.join(root, "WireGuard", "wireguard.exe")
        if os.path.isfile(p):
            return p
    return None

class NorthVPN:
    def __init__(self, root):
        self.root = root
        root.title("NorthVPN")
        root.geometry("680x440")
        root.minsize(600, 400)
        root.configure(bg="#0b1020")
        self.wg = wireguard_exe()
        self.conf = None
        self.tunnel = None
        self.connected = False
        self.ui()
        self.update_state()

    def ui(self):
        tk.Label(self.root, text="NORTHVPN", bg="#0b1020", fg="#f4f7ff",
                 font=("Segoe UI", 25, "bold")).pack(anchor="w", padx=30, pady=(28, 2))
        tk.Label(self.root, text="VPN-клиент для Windows на WireGuard",
                 bg="#0b1020", fg="#91a4c7", font=("Segoe UI", 10)).pack(anchor="w", padx=31)

        panel = tk.Frame(self.root, bg="#14213a")
        panel.pack(fill="x", padx=30, pady=25)
        self.dot = tk.Label(panel, text="●", bg="#14213a", fg="#8492a8", font=("Segoe UI", 18))
        self.dot.pack(side="left", padx=(18, 10), pady=18)
        self.status = tk.Label(panel, text="Не подключено", bg="#14213a", fg="#f0f4ff",
                               font=("Segoe UI", 11, "bold"))
        self.status.pack(side="left")
        self.btn = tk.Button(panel, text="Подключить", command=self.toggle, bg="#2878e8",
                             fg="white", activebackground="#1e66cc", relief="flat",
                             padx=22, pady=10, font=("Segoe UI", 10, "bold"))
        self.btn.pack(side="right", padx=16, pady=12)

        tk.Label(self.root, text="КОНФИГУРАЦИЯ VPN", bg="#0b1020", fg="#8fa5cb",
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=31)
        self.file_label = tk.Label(self.root, text="Файл сервера не выбран",
                                   bg="#0b1020", fg="#d5def0", font=("Segoe UI", 10))
        self.file_label.pack(anchor="w", padx=31, pady=(8, 12))
        tk.Button(self.root, text="Выбрать конфигурацию WireGuard (.conf)",
                  command=self.import_conf, bg="#1b2a45", fg="#eef3ff",
                  activebackground="#293d60", relief="flat", padx=15, pady=10).pack(anchor="w", padx=30)

        tk.Label(self.root,
                 text="Для подключения нужен действующий конфигурационный файл от VPN-сервера. "
                      "Установщик включает официальный WireGuard, но не содержит VPN-серверов.",
                 bg="#0b1020", fg="#8496b7", font=("Segoe UI", 9),
                 wraplength=610, justify="left").pack(anchor="w", padx=31, pady=25)

    def import_conf(self):
        path = filedialog.askopenfilename(filetypes=[("WireGuard config", "*.conf")])
        if not path:
            return
        try:
            data = open(path, "r", encoding="utf-8").read()
            if "[Interface]" not in data or "[Peer]" not in data:
                raise ValueError("В файле нет секций [Interface] и [Peer].")
            name = "northvpn-" + str(abs(hash(os.path.abspath(path)))) + ".conf"
            dest = os.path.join(CONFIG_DIR, name)
            with open(dest, "w", encoding="utf-8") as f:
                f.write(data)
            self.conf = dest
            self.tunnel = os.path.splitext(name)[0]
            self.file_label.config(text=os.path.basename(path))
            self.status.config(text="Конфигурация готова")
        except Exception as e:
            messagebox.showerror("Импорт не выполнен", str(e))

    def running(self):
        if not self.tunnel:
            return False
        service = "WireGuardTunnel$" + self.tunnel
        p = subprocess.run(["sc.exe", "query", service], capture_output=True, text=True,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return "RUNNING" in (p.stdout + p.stderr)

    def update_state(self):
        self.connected = self.running()
        if self.connected:
            self.dot.config(fg="#42d392")
            self.status.config(text="VPN подключён")
            self.btn.config(text="Отключить", bg="#a83c52")
        else:
            self.dot.config(fg="#8492a8")
            if self.conf:
                self.status.config(text="Готово к подключению")
            else:
                self.status.config(text="Не подключено")
            self.btn.config(text="Подключить", bg="#2878e8")
        self.root.after(1800, self.update_state)

    def toggle(self):
        if not admin():
            messagebox.showinfo("Подтверждение Windows",
                                "Для управления VPN потребуется подтвердить запрос администратора.")
            elevate()
        if not self.wg:
            messagebox.showerror("WireGuard не найден",
                                 "Переустановите NorthVPN, чтобы установить компонент WireGuard.")
            return
        if not self.conf:
            messagebox.showwarning("Нет сервера",
                                   "Сначала выберите действующий файл .conf от VPN-сервера.")
            return
        try:
            if self.running():
                subprocess.run([self.wg, "/uninstalltunnelservice", self.tunnel],
                               check=True, timeout=30)
            else:
                subprocess.run([self.wg, "/installtunnelservice", self.conf],
                               check=True, timeout=30)
        except Exception as e:
            messagebox.showerror("Ошибка WireGuard", str(e))

if __name__ == "__main__":
    if os.name != "nt":
        raise SystemExit("NorthVPN работает только в Windows.")
    root = tk.Tk()
    NorthVPN(root)
    root.mainloop()
