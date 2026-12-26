import os
import sys
import shutil
import tempfile
import subprocess
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
import winreg

APP_NAME = "REDLINE"
RED = "#ff3030"
BG = "#0b0b0d"
PANEL = "#151518"
PANEL2 = "#1d1d22"
TEXT = "#f4f4f5"
MUTED = "#a1a1aa"

def run_command(args):
    try:
        return subprocess.run(args, capture_output=True, text=True, shell=False, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except Exception as exc:
        return None

def is_admin():
    try:
        import ctypes
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False

class RedlineApp:
    def __init__(self, root):
        self.root = root
        self.root.title("REDLINE — Ultimate Windows Optimizer")
        self.root.geometry("1020x700")
        self.root.minsize(860, 600)
        self.root.configure(bg=BG)
        self._style()
        self._build()
        self.refresh_monitor()

    def _style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure("TNotebook", background=BG, borderwidth=0)
        style.configure("TNotebook.Tab", background=PANEL2, foreground=TEXT, padding=(18, 10), borderwidth=0)
        style.map("TNotebook.Tab", background=[("selected", RED)], foreground=[("selected", "white")])
        style.configure("Treeview", background=PANEL, fieldbackground=PANEL, foreground=TEXT, rowheight=27, borderwidth=0)
        style.configure("Treeview.Heading", background=PANEL2, foreground=TEXT, relief="flat")
        style.map("Treeview", background=[("selected", "#5a1717")], foreground=[("selected", "white")])

    def _button(self, parent, label, command, primary=False):
        b = tk.Button(parent, text=label, command=command, bg=RED if primary else PANEL2,
                      fg="white", activebackground="#ff5555" if primary else "#33333a",
                      activeforeground="white", relief="flat", bd=0, padx=16, pady=10,
                      cursor="hand2", font=("Segoe UI", 9, "bold"))
        b.bind("<Enter>", lambda e: b.configure(bg="#ff4b4b" if primary else "#303037"))
        b.bind("<Leave>", lambda e: b.configure(bg=RED if primary else PANEL2))
        return b

    def _build(self):
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=24, pady=(20, 12))
        tk.Label(header, text="RED", fg=TEXT, bg=BG, font=("Segoe UI", 25, "bold")).pack(side="left")
        tk.Label(header, text="LINE", fg=RED, bg=BG, font=("Segoe UI", 25, "bold")).pack(side="left")
        tk.Label(header, text="ULTIMATE WINDOWS OPTIMIZER", fg=MUTED, bg=BG,
                 font=("Segoe UI", 9, "bold")).pack(side="left", padx=18, pady=(12, 0))
        self.admin_label = tk.Label(header, text="ADMIN" if is_admin() else "STANDARD USER",
                                    fg="#6ee7a8" if is_admin() else "#fbbf24", bg=BG,
                                    font=("Segoe UI", 8, "bold"))
        self.admin_label.pack(side="right", pady=12)

        self.status = tk.StringVar(value="Добро пожаловать в REDLINE. Перед системными изменениями создайте точку восстановления Windows.")
        statusbar = tk.Label(self.root, textvariable=self.status, bg="#211012", fg="#ffb4b4",
                             anchor="w", padx=14, pady=9, font=("Segoe UI", 9))
        statusbar.pack(fill="x", padx=24, pady=(0, 12))

        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(fill="both", expand=True, padx=24, pady=(0, 18))
        self._overview_tab()
        self._tweaks_tab()
        self._cleanup_tab()
        self._startup_tab()
        self._monitor_tab()
        footer = tk.Label(self.root, text="CREATED BY ROUD  •  REDLINE", bg=BG, fg="#777780",
                          font=("Segoe UI", 8, "bold"))
        footer.pack(pady=(0, 10))

    def _page(self, title):
        frame = tk.Frame(self.tabs, bg=BG)
        self.tabs.add(frame, text=title)
        return frame

    def _section(self, parent, title, desc=""):
        box = tk.Frame(parent, bg=PANEL, padx=18, pady=16, highlightbackground="#303037", highlightthickness=1)
        box.pack(fill="x", padx=16, pady=10)
        tk.Label(box, text=title, bg=PANEL, fg=TEXT, font=("Segoe UI", 12, "bold")).pack(anchor="w")
        if desc:
            tk.Label(box, text=desc, bg=PANEL, fg=MUTED, font=("Segoe UI", 9), wraplength=850, justify="left").pack(anchor="w", pady=(5, 10))
        return box

    def _overview_tab(self):
        page = self._page("Обзор")
        hero = self._section(page, "ПРОИЗВОДИТЕЛЬНОСТЬ ПОД КОНТРОЛЕМ",
                             "REDLINE объединяет безопасные инструменты обслуживания Windows. Некоторые действия требуют прав администратора.")
        row = tk.Frame(hero, bg=PANEL); row.pack(anchor="w")
        self._button(row, "ОЧИСТИТЬ TEMP", self.clean_temp, True).pack(side="left", padx=(0, 8))
        self._button(row, "СБРОСИТЬ DNS", self.flush_dns).pack(side="left", padx=8)
        self._button(row, "ОТКРЫТЬ ДИСПЕТЧЕР ЗАДАЧ", lambda: self.open_tool("taskmgr")).pack(side="left", padx=8)
        info = self._section(page, "ВАЖНО", "REDLINE не отключает Защитник Windows, брандмауэр или Центр обновления. Перед изменением параметров рекомендуется создать точку восстановления. Изменения применяйте осознанно.")
        self._button(info, "ОТКРЫТЬ ЗАЩИТУ СИСТЕМЫ", lambda: self.open_tool("SystemPropertiesProtection.exe")).pack(anchor="w")

    def _tweaks_tab(self):
        page = self._page("Игровые твики")
        box = self._section(page, "ИГРОВЫЕ ПАРАМЕТРЫ", "Переключатели меняют параметры текущего пользователя Windows. Можно вернуть исходные значения вручную в этом же окне.")
        self.dvr_var = tk.BooleanVar(value=False)
        self.trans_var = tk.BooleanVar(value=False)
        tk.Checkbutton(box, text="Отключить захват Game DVR для текущего пользователя", variable=self.dvr_var,
                       bg=PANEL, fg=TEXT, selectcolor=PANEL2, activebackground=PANEL, activeforeground=TEXT,
                       font=("Segoe UI", 10)).pack(anchor="w", pady=5)
        tk.Checkbutton(box, text="Отключить прозрачность интерфейса Windows", variable=self.trans_var,
                       bg=PANEL, fg=TEXT, selectcolor=PANEL2, activebackground=PANEL, activeforeground=TEXT,
                       font=("Segoe UI", 10)).pack(anchor="w", pady=5)
        row = tk.Frame(box, bg=PANEL); row.pack(anchor="w", pady=(12, 0))
        self._button(row, "ПРИМЕНИТЬ ВЫБРАННОЕ", self.apply_tweaks, True).pack(side="left", padx=(0, 8))
        self._button(row, "ОТКРЫТЬ ИГРОВОЙ РЕЖИМ", lambda: self.open_uri("ms-settings:gaming-gamemode")).pack(side="left", padx=8)
        self._button(row, "ГРАФИЧЕСКИЕ НАСТРОЙКИ", lambda: self.open_uri("ms-settings:display-advancedgraphics")).pack(side="left", padx=8)

    def apply_tweaks(self):
        try:
            key_path = r"Software\Microsoft\Windows\CurrentVersion\GameDVR"
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, key_path) as key:
                winreg.SetValueEx(key, "AppCaptureEnabled", 0, winreg.REG_DWORD, 0 if self.dvr_var.get() else 1)
            key_path2 = r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, key_path2) as key:
                winreg.SetValueEx(key, "EnableTransparency", 0, winreg.REG_DWORD, 0 if self.trans_var.get() else 1)
            self.status.set("Выбранные параметры применены для текущего пользователя.")
            messagebox.showinfo("REDLINE", "Настройки применены. Для некоторых изменений может потребоваться выход из системы.")
        except Exception as exc:
            messagebox.showerror("REDLINE", f"Не удалось применить настройки:\n{exc}")

    def _cleanup_tab(self):
        page = self._page("Очистка")
        box = self._section(page, "ОБСЛУЖИВАНИЕ WINDOWS", "Очистка удаляет временные файлы текущего пользователя и системные временные файлы, если Windows разрешает доступ. Личные документы не затрагиваются.")
        self._button(box, "ОЧИСТИТЬ ВРЕМЕННЫЕ ФАЙЛЫ", self.clean_temp, True).pack(anchor="w", pady=4)
        self._button(box, "СБРОСИТЬ DNS-КЭШ", self.flush_dns).pack(anchor="w", pady=4)
        self._button(box, "ЗАПУСТИТЬ ОЧИСТКУ ДИСКА WINDOWS", lambda: self.open_tool("cleanmgr.exe")).pack(anchor="w", pady=4)
        self._button(box, "ОТКРЫТЬ ПАРАМЕТРЫ ХРАНИЛИЩА", lambda: self.open_uri("ms-settings:storagesense")).pack(anchor="w", pady=4)

    def clean_temp(self):
        if not messagebox.askyesno("Подтверждение", "Удалить содержимое временных папок? Файлы, занятые Windows или приложениями, будут пропущены."):
            return
        folders = [Path(tempfile.gettempdir()), Path(os.environ.get("WINDIR", r"C:\Windows")) / "Temp"]
        removed = 0
        for folder in folders:
            if not folder.exists():
                continue
            for item in folder.iterdir():
                try:
                    if item.is_file() or item.is_symlink():
                        item.unlink(); removed += 1
                    elif item.is_dir():
                        shutil.rmtree(item); removed += 1
                except (PermissionError, OSError):
                    pass
        self.status.set(f"Очистка завершена. Удалено объектов: {removed}. Занятые файлы пропущены.")
        messagebox.showinfo("REDLINE", f"Очистка завершена.\nУдалено объектов: {removed}")

    def flush_dns(self):
        if not messagebox.askyesno("Подтверждение", "Выполнить ipconfig /flushdns?"):
            return
        result = run_command(["ipconfig", "/flushdns"])
        if result and result.returncode == 0:
            self.status.set("DNS-кэш успешно очищен.")
            messagebox.showinfo("REDLINE", result.stdout.strip() or "DNS-кэш очищен.")
        else:
            messagebox.showerror("REDLINE", "Не удалось очистить DNS-кэш. Попробуйте запустить REDLINE от имени администратора.")

    def _startup_tab(self):
        page = self._page("Автозагрузка")
        box = self._section(page, "ПАПКА АВТОЗАГРУЗКИ", "Откройте стандартные папки автозагрузки Windows и самостоятельно проверьте ярлыки. Не удаляйте неизвестные элементы, если не уверены в их назначении.")
        self._button(box, "АВТОЗАГРУЗКА ТЕКУЩЕГО ПОЛЬЗОВАТЕЛЯ", lambda: self.open_tool("explorer.exe shell:startup")).pack(anchor="w", pady=4)
        self._button(box, "ОБЩАЯ АВТОЗАГРУЗКА", lambda: self.open_uri("shell:common startup")).pack(anchor="w", pady=4)
        self._button(box, "ОТКРЫТЬ НАСТРОЙКИ ПРИЛОЖЕНИЙ АВТОЗАПУСКА", lambda: self.open_uri("ms-settings:startupapps")).pack(anchor="w", pady=4)

    def _monitor_tab(self):
        page = self._page("Мониторинг")
        box = self._section(page, "СОСТОЯНИЕ СИСТЕМЫ", "Данные обновляются автоматически. Для показателей CPU и RAM используется библиотека psutil.")
        self.monitor_labels = {}
        for key, title in [("cpu", "Загрузка CPU"), ("ram", "Использование RAM"), ("disk", "Свободное место диска"), ("gpu", "Графический адаптер")]:
            line = tk.Frame(box, bg=PANEL); line.pack(fill="x", pady=7)
            tk.Label(line, text=title, bg=PANEL, fg=MUTED, font=("Segoe UI", 10)).pack(side="left")
            value = tk.Label(line, text="Получение данных...", bg=PANEL, fg=TEXT, font=("Segoe UI", 10, "bold"))
            value.pack(side="right")
            self.monitor_labels[key] = value
        self._button(box, "ОБНОВИТЬ СЕЙЧАС", self.refresh_monitor).pack(anchor="w", pady=(12, 0))

    def refresh_monitor(self):
        try:
            import psutil
            cpu = psutil.cpu_percent(interval=None)
            ram = psutil.virtual_memory()
            disk = psutil.disk_usage(os.environ.get("SystemDrive", "C:") + "\\")
            self.monitor_labels["cpu"].configure(text=f"{cpu:.0f}%")
            self.monitor_labels["ram"].configure(text=f"{ram.percent:.0f}% ({ram.used // (1024**3)} / {ram.total // (1024**3)} GB)")
            self.monitor_labels["disk"].configure(text=f"{disk.free // (1024**3)} GB свободно")
        except Exception:
            for k in ("cpu", "ram", "disk"):
                self.monitor_labels[k].configure(text="Нет данных")
        gpu = "Не определён"
        try:
            r = run_command(["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_VideoController | Select-Object -First 1 -ExpandProperty Name)"])
            if r and r.returncode == 0 and r.stdout.strip():
                gpu = r.stdout.strip()
        except Exception:
            pass
        self.monitor_labels["gpu"].configure(text=gpu[:55])
        self.root.after(4000, self.refresh_monitor)

    def open_tool(self, command):
        try:
            if " " in command:
                subprocess.Popen(command, shell=True)
            else:
                os.startfile(command)
        except Exception as exc:
            messagebox.showerror("REDLINE", f"Не удалось открыть инструмент:\n{exc}")

    def open_uri(self, uri):
        try:
            os.startfile(uri)
        except Exception as exc:
            messagebox.showerror("REDLINE", f"Не удалось открыть раздел Windows:\n{exc}")

def main():
    if os.name != "nt":
        print("REDLINE предназначен для Windows 10/11.")
        return
    root = tk.Tk()
    RedlineApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
