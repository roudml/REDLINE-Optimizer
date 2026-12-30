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
import json
import hashlib
import hmac
import secrets
import re

APP_NAME = "REDLINE"
RED = "#ff2638"
BG = "#08090c"
PANEL = "#12151b"
PANEL2 = "#1b2029"
TEXT = "#f5f7fb"
MUTED = "#929baa"
EDGE = "#303743"
DARK_RED = "#310d16"
BLUE = "#3978ff"
PURPLE = "#9b59ff"

def resource_path(name):
    base = getattr(sys, "_MEIPASS", str(Path(__file__).resolve().parent))
    return str(Path(base) / name)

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
        self.root.geometry("1120x760")
        self.root.minsize(900, 640)
        self.root.configure(bg=BG)
        self.settings_path = Path(os.environ.get("APPDATA", str(Path.home()))) / "REDLINE" / "settings.json"
        self.settings = self._load_settings()
        self.account_path = Path(os.environ.get("APPDATA", str(Path.home()))) / "REDLINE" / "accounts.json"
        self.current_account = None
        self.accent = self.settings.get("accent", RED)
        self.animations_enabled = self.settings.get("animations", True)
        self.button_widgets = []
        self._style()
        self._build()
        self._apply_interface_settings()
        self.refresh_monitor()

    def _style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure("TNotebook", background=BG, borderwidth=0, tabmargins=(3, 5, 3, 0))
        style.configure("TNotebook.Tab", background=PANEL2, foreground=MUTED, padding=(17, 12), borderwidth=0, font=("Segoe UI", 9, "bold"))
        style.map("TNotebook.Tab", background=[("selected", self.accent), ("active", "#303744")], foreground=[("selected", "white"), ("active", TEXT)])
        style.configure("Treeview", background=PANEL, fieldbackground=PANEL, foreground=TEXT, rowheight=27, borderwidth=0)
        style.configure("Treeview.Heading", background=PANEL2, foreground=TEXT, relief="flat")
        style.map("Treeview", background=[("selected", "#5a1717")], foreground=[("selected", "white")])

    def _button(self, parent, label, command, primary=False):
        normal = self.accent if primary else PANEL2
        hover = self._mix_color(normal, "#ffffff", 0.13)
        b = tk.Button(parent, text=label, command=command, bg=normal, fg="white",
                      activebackground=hover, activeforeground="white", relief="flat", bd=0,
                      padx=17, pady=10, cursor="hand2", font=("Segoe UI", 9, "bold"),
                      highlightthickness=1, highlightbackground=normal)
        b._redline_primary = primary
        b._redline_normal = normal
        b._redline_hover = hover
        b.bind("<Enter>", lambda e, w=b: self._animate_button(w, w._redline_normal, w._redline_hover))
        b.bind("<Leave>", lambda e, w=b: self._animate_button(w, w._redline_hover, w._redline_normal))
        self.button_widgets.append(b)
        return b

    @staticmethod
    def _mix_color(a, b, amount):
        try:
            a = a.lstrip("#"); b = b.lstrip("#")
            vals = [round(int(a[i:i+2], 16) * (1-amount) + int(b[i:i+2], 16) * amount) for i in (0,2,4)]
            return "#%02x%02x%02x" % tuple(vals)
        except Exception:
            return a

    def _animate_button(self, widget, start, end):
        if not self.animations_enabled:
            widget.configure(bg=end)
            return
        steps = 5
        def frame(i=0):
            if not widget.winfo_exists():
                return
            widget.configure(bg=self._mix_color(start, end, (i+1)/steps))
            if i + 1 < steps:
                self.root.after(18, lambda: frame(i+1))
        frame()

    def _load_settings(self):
        try:
            with open(self.settings_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if data.get("accent") not in (RED, BLUE, PURPLE):
                data["accent"] = RED
            return data
        except Exception:
            return {"accent": RED, "animations": True, "density": "Стандартный"}

    def _save_settings(self):
        try:
            self.settings_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.settings_path, "w", encoding="utf-8") as f:
                json.dump(self.settings, f, ensure_ascii=False, indent=2)
        except Exception as exc:
            messagebox.showwarning("REDLINE", f"Не удалось сохранить настройки интерфейса: {exc}")

    def _apply_interface_settings(self):
        self.accent = self.settings.get("accent", RED)
        self.animations_enabled = bool(self.settings.get("animations", True))
        try:
            self.tabs.tab(0, text="Обзор")
            style = ttk.Style()
            style.map("TNotebook.Tab", background=[("selected", self.accent)])
        except Exception:
            pass
        for b in getattr(self, "button_widgets", []):
            if b.winfo_exists():
                normal = self.accent if getattr(b, "_redline_primary", False) else PANEL2
                hover = self._mix_color(normal, "#ffffff", 0.13)
                b._redline_normal, b._redline_hover = normal, hover
                b.configure(bg=normal, activebackground=hover)
        self.root.configure(bg=BG)
        if self.settings.get("density") == "Компактный":
            self.root.geometry("1000x680")
        else:
            self.root.geometry("1120x760")

    def _settings_tab(self):
        page = self._page("Настройки")
        box = self._section(page, "ВНЕШНИЙ ВИД", "Настрой интерфейс REDLINE под себя. Изменения сохраняются на этом компьютере.")
        tk.Label(box, text="Акцентный цвет", bg=PANEL, fg=TEXT, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(2, 5))
        self.accent_var = tk.StringVar(value={RED: "Красный", BLUE: "Синий", PURPLE: "Фиолетовый"}.get(self.accent, "Красный"))
        accent_menu = ttk.Combobox(box, textvariable=self.accent_var, values=["Красный", "Синий", "Фиолетовый"], state="readonly", width=22)
        accent_menu.pack(anchor="w", pady=(0, 12))
        tk.Label(box, text="Анимация кнопок", bg=PANEL, fg=TEXT, font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.anim_var = tk.BooleanVar(value=self.animations_enabled)
        tk.Checkbutton(box, text="Плавная анимация при наведении", variable=self.anim_var, bg=PANEL, fg=TEXT,
                       selectcolor=PANEL2, activebackground=PANEL, activeforeground=TEXT, font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 12))
        tk.Label(box, text="Плотность интерфейса", bg=PANEL, fg=TEXT, font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.density_var = tk.StringVar(value=self.settings.get("density", "Стандартный"))
        density_menu = ttk.Combobox(box, textvariable=self.density_var, values=["Компактный", "Стандартный"], state="readonly", width=22)
        density_menu.pack(anchor="w", pady=(4, 14))
        self._button(box, "СОХРАНИТЬ НАСТРОЙКИ", self.save_interface_settings, True).pack(anchor="w")

    def save_interface_settings(self):
        self.settings["accent"] = {"Красный": RED, "Синий": BLUE, "Фиолетовый": PURPLE}.get(self.accent_var.get(), RED)
        self.settings["animations"] = bool(self.anim_var.get())
        self.settings["density"] = self.density_var.get()
        self._save_settings()
        self._apply_interface_settings()
        self.status.set("Настройки интерфейса сохранены.")
        messagebox.showinfo("REDLINE", "Настройки интерфейса сохранены. Цвет и анимации применены.")


    def _load_accounts(self):
        try:
            with open(self.account_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, dict) else {}
        except Exception:
            return {}

    def _save_accounts(self, data):
        self.account_path.parent.mkdir(parents=True, exist_ok=True)
        temp = self.account_path.with_suffix(".tmp")
        with open(temp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        temp.replace(self.account_path)

    @staticmethod
    def _password_digest(password, salt):
        return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 310000).hex()

    def _account_tab(self):
        page = self._page("Аккаунт")
        box = self._section(
            page, "АККАУНТ REDLINE",
            "Создай локальный аккаунт или войди в существующий. Аккаунты хранятся только на этом компьютере."
        )
        self.account_status_var = tk.StringVar(value="Сейчас вы не вошли в аккаунт.")
        tk.Label(box, textvariable=self.account_status_var, bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(2, 12))

        form = tk.Frame(box, bg=PANEL)
        form.pack(fill="x", anchor="w")
        tk.Label(form, text="Логин", bg=PANEL, fg=MUTED).grid(row=0, column=0, sticky="w", padx=(0, 10), pady=5)
        self.account_username = tk.Entry(form, bg=PANEL2, fg=TEXT, insertbackground=TEXT, relief="flat", width=28)
        self.account_username.grid(row=0, column=1, sticky="w", pady=5, ipady=6)
        tk.Label(form, text="Пароль", bg=PANEL, fg=MUTED).grid(row=1, column=0, sticky="w", padx=(0, 10), pady=5)
        self.account_password = tk.Entry(form, bg=PANEL2, fg=TEXT, insertbackground=TEXT,
                                         relief="flat", width=28, show="•")
        self.account_password.grid(row=1, column=1, sticky="w", pady=5, ipady=6)

        buttons = tk.Frame(box, bg=PANEL)
        buttons.pack(anchor="w", pady=(12, 8))
        self._button(buttons, "ЗАРЕГИСТРИРОВАТЬСЯ", self.register_account, True).pack(side="left", padx=(0, 8))
        self._button(buttons, "ВОЙТИ", self.login_account).pack(side="left", padx=8)
        self._button(buttons, "ВЫЙТИ", self.logout_account).pack(side="left", padx=8)

        note = self._section(
            page, "О ПРАВАХ PREMIUM",
            "В этой локальной сборке имя roud получает роль Premium без срока окончания; остальные имена — Standard. "
            "Это локальная демонстрационная система: без сервера нельзя надёжно подтвердить владельца имени, "
            "а файлы на компьютере можно изменить. Не используй здесь пароль от почты, Steam, Epic или других сервисов."
        )
        self._update_account_ui()

    def _update_account_ui(self):
        if not hasattr(self, "account_status_var"):
            return
        if self.current_account:
            name = self.current_account
            role = "PREMIUM НАВСЕГДА" if name.casefold() == "roud" else "STANDARD"
            self.account_status_var.set(f"Вы вошли как: {name}  •  {role}")
            self.admin_label.configure(text=f"{name.upper()} • {role}",
                                       fg="#6ee7a8" if role.startswith("PREMIUM") else "#fbbf24")
        else:
            self.account_status_var.set("Сейчас вы не вошли в аккаунт. Доступен режим Standard.")
            self.admin_label.configure(text="НЕ ВОШЁЛ", fg="#fbbf24")

    def register_account(self):
        username = self.account_username.get().strip()
        password = self.account_password.get()
        if not re.fullmatch(r"[A-Za-z0-9_]{3,24}", username):
            messagebox.showwarning("REDLINE", "Логин: 3–24 символа, только латинские буквы, цифры и _.")
            return
        if len(password) < 10:
            messagebox.showwarning("REDLINE", "Придумай пароль длиной не менее 10 символов.")
            return
        accounts = self._load_accounts()
        key = username.casefold()
        if key in accounts:
            messagebox.showwarning("REDLINE", "Такой аккаунт уже существует. Попробуй войти.")
            return
        salt = secrets.token_bytes(16)
        accounts[key] = {
            "username": username,
            "salt": salt.hex(),
            "password_hash": self._password_digest(password, salt),
            "role": "premium" if key == "roud" else "standard"
        }
        try:
            self._save_accounts(accounts)
        except Exception as exc:
            messagebox.showerror("REDLINE", f"Не удалось сохранить аккаунт: {exc}")
            return
        self.current_account = username
        self.account_password.delete(0, "end")
        self._update_account_ui()
        messagebox.showinfo("REDLINE", "Аккаунт создан. " +
                            ("Для roud активирован постоянный Premium." if key == "roud" else "Назначен Standard."))

    def login_account(self):
        username = self.account_username.get().strip()
        password = self.account_password.get()
        accounts = self._load_accounts()
        record = accounts.get(username.casefold())
        if not record:
            messagebox.showerror("REDLINE", "Аккаунт не найден или пароль неверный.")
            return
        try:
            salt = bytes.fromhex(record["salt"])
            actual = self._password_digest(password, salt)
            valid = hmac.compare_digest(actual, record["password_hash"])
        except Exception:
            valid = False
        if not valid:
            messagebox.showerror("REDLINE", "Аккаунт не найден или пароль неверный.")
            return
        self.current_account = record.get("username", username)
        self.account_password.delete(0, "end")
        self._update_account_ui()
        messagebox.showinfo("REDLINE", f"Вход выполнен. Роль: {'Premium навсегда' if username.casefold() == 'roud' else 'Standard'}.")

    def logout_account(self):
        self.current_account = None
        self.account_password.delete(0, "end")
        self._update_account_ui()
        messagebox.showinfo("REDLINE", "Вы вышли из аккаунта.")

    def _premium_tab(self):
        page = self._page("PREMIUM")
        hero = self._section(page, "REDLINE PREMIUM", "Расширенные инструменты и дополнительные профили производительности. Премиум-функции пока находятся в разработке.")
        tk.Label(hero, text="PREMIUM", bg=PANEL, fg=self.accent, font=("Segoe UI", 22, "bold")).pack(anchor="w", pady=(4, 8))
        for title, desc in [
            ("Расширенные профили", "Отдельные профили для игр, работы и экономии энергии."),
            ("Глубокая диагностика", "Подробная информация о загрузке и состоянии системы."),
            ("Автоматическое обслуживание", "Настраиваемые напоминания и сценарии обслуживания.")]:
            row = tk.Frame(hero, bg=PANEL2, padx=12, pady=10)
            row.pack(fill="x", pady=5)
            tk.Label(row, text="🔒  " + title, bg=PANEL2, fg=TEXT, font=("Segoe UI", 10, "bold")).pack(anchor="w")
            tk.Label(row, text=desc, bg=PANEL2, fg=MUTED, font=("Segoe UI", 9), wraplength=800, justify="left").pack(anchor="w", pady=(4, 0))
        self._button(hero, "УЗНАТЬ О REDLINE PREMIUM", lambda: messagebox.showinfo("REDLINE PREMIUM", "Премиум-лицензирование ещё не подключено. Не вводите и не покупайте ключи на сторонних сайтах."), True).pack(anchor="w", pady=(12, 0))

    def _build(self):
        # Thin signature strip and compact gaming-style header.
        tk.Frame(self.root, bg=RED, height=4).pack(fill="x")
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=26, pady=(17, 12))

        brand = tk.Frame(header, bg=BG)
        brand.pack(side="left")
        logo = tk.Frame(brand, bg=BG)
        logo.pack(anchor="w")
        tk.Label(logo, text="RED", fg=TEXT, bg=BG, font=("Segoe UI", 27, "bold")).pack(side="left")
        tk.Label(logo, text="LINE", fg=RED, bg=BG, font=("Segoe UI", 27, "bold")).pack(side="left")
        tk.Label(brand, text="ULTIMATE WINDOWS OPTIMIZER  /  PERFORMANCE CONTROL",
                 fg=MUTED, bg=BG, font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(0, 1))

        right = tk.Frame(header, bg=BG)
        right.pack(side="right", anchor="center")
        tk.Label(right, text="SYSTEM STATUS", fg=MUTED, bg=BG,
                 font=("Segoe UI", 7, "bold")).pack(anchor="e")
        self.admin_label = tk.Label(right, text="●  НЕ ВОШЁЛ", fg="#fbbf24", bg=BG,
                                    font=("Segoe UI", 9, "bold"))
        self.admin_label.pack(anchor="e", pady=(3, 0))

        status_wrap = tk.Frame(self.root, bg=DARK_RED, highlightbackground="#5b1b28", highlightthickness=1)
        status_wrap.pack(fill="x", padx=26, pady=(0, 13))
        tk.Frame(status_wrap, bg=RED, width=4).pack(side="left", fill="y")
        self.status = tk.StringVar(value="Добро пожаловать в REDLINE. Перед системными изменениями создайте точку восстановления Windows.")
        tk.Label(status_wrap, textvariable=self.status, bg=DARK_RED, fg="#ffc3cb",
                 anchor="w", padx=13, pady=10, font=("Segoe UI", 9)).pack(fill="x")

        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(fill="both", expand=True, padx=26, pady=(0, 13))
        self._overview_tab()
        self._tweaks_tab()
        self._games_tab()
        self._cleanup_tab()
        self._startup_tab()
        self._monitor_tab()
        self._settings_tab()
        self._premium_tab()
        self._account_tab()

        footer = tk.Frame(self.root, bg=BG)
        footer.pack(fill="x", padx=28, pady=(0, 9))
        tk.Frame(footer, bg=EDGE, height=1).pack(fill="x", pady=(0, 7))
        tk.Label(footer, text="ROUD  •  REDLINE", bg=BG, fg="#747e8c",
                 font=("Segoe UI", 8, "bold")).pack(side="left")
        tk.Label(footer, text="BUILT FOR PERFORMANCE", bg=BG, fg="#515b69",
                 font=("Segoe UI", 7, "bold")).pack(side="right")

    def _page(self, title):
        frame = tk.Frame(self.tabs, bg=BG)
        self.tabs.add(frame, text=title)
        return frame

    def _section(self, parent, title, desc=""):
        outer = tk.Frame(parent, bg=PANEL, highlightbackground=EDGE, highlightthickness=1)
        outer.pack(fill="x", padx=16, pady=10)
        tk.Frame(outer, bg=RED, width=3).pack(side="left", fill="y")
        box = tk.Frame(outer, bg=PANEL, padx=17, pady=15)
        box.pack(side="left", fill="both", expand=True)
        tk.Label(box, text=title, bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w")
        tk.Frame(box, bg=RED, height=2, width=42).pack(anchor="w", pady=(6, 2))
        if desc:
            tk.Label(box, text=desc, bg=PANEL, fg=MUTED, font=("Segoe UI", 9),
                     wraplength=900, justify="left").pack(anchor="w", pady=(5, 10))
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


    def _games_tab(self):
        page = self._page("Игровые профили")
        box = self._section(
            page, "ИНДИВИДУАЛЬНЫЕ ПРОФИЛИ ИГР",
            "Рекомендации рассчитаны на твой ПК: AMD FX-6300, GTX 1050 Ti, 16 ГБ RAM, Windows 10. "
            "Профили не обещают фиксированный прирост FPS: результат зависит от температуры, драйвера и сцены."
        )
        self.game_var = tk.StringVar(value="Fortnite")
        tk.Label(box, text="Выбери игру", bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(2, 5))
        chooser = ttk.Combobox(
            box, textvariable=self.game_var,
            values=["Fortnite", "Counter-Strike 2", "Roblox", "Dota 2"],
            state="readonly", width=28
        )
        chooser.pack(anchor="w", pady=(0, 10))
        chooser.bind("<<ComboboxSelected>>", lambda _e: self._show_game_profile())

        self.game_profile_text = tk.Text(
            box, height=15, wrap="word", bg=PANEL2, fg=TEXT,
            insertbackground=TEXT, relief="flat", padx=12, pady=10,
            font=("Segoe UI", 9)
        )
        self.game_profile_text.pack(fill="both", expand=True, pady=(0, 10))
        self.game_profile_text.configure(state="disabled")

        actions = tk.Frame(box, bg=PANEL)
        actions.pack(anchor="w", fill="x")
        self._button(actions, "ОТКРЫТЬ НАСТРОЙКИ ГРАФИКИ WINDOWS",
                     lambda: self.open_uri("ms-settings:display-advancedgraphics"), True).pack(side="left", padx=(0, 8))
        self._button(actions, "ОТКРЫТЬ ИГРОВОЙ РЕЖИМ",
                     lambda: self.open_uri("ms-settings:gaming-gamemode")).pack(side="left", padx=8)
        self._button(actions, "ПАПКА КОНФИГУРАЦИИ FORTNITE",
                     self.open_fortnite_config).pack(side="left", padx=8)
        self._show_game_profile()

    def _show_game_profile(self):
        profiles = {
            "Fortnite": (
                "FORTNITE — ПРИОРИТЕТ: СТАБИЛЬНЫЙ FPS\\n\\n"
                "• Rendering Mode: Performance Mode; перезапусти игру после переключения.\\n"
                "• Разрешение для первого теста: 1280×720. Затем сравни 1600×900.\\n"
                "• V-Sync: Off; Motion Blur: Off; Shadows: Off.\\n"
                "• Textures / Effects / Post Processing: Low.\\n"
                "• Удали High Resolution Textures через Epic Games Launcher, если они установлены.\\n"
                "• В Windows назначь Fortnite режим «Высокая производительность» в параметрах графики.\\n\\n"
                "ВАЖНО: GTX 1050 Ti не поддерживает DLSS. Не включай случайные .reg-твики. "
                "Начни с Performance Mode и сравни FPS в одинаковой сцене."
            ),
            "Counter-Strike 2": (
                "CS2 — ПРИОРИТЕТ: ВРЕМЯ КАДРА И ОТЗЫВЧИВОСТЬ\\n\\n"
                "• Разрешение: начни с 1280×720 или 1600×900 и сравни.\\n"
                "• Режим отображения: полноэкранный.\\n"
                "• V-Sync: Off.\\n"
                "• Global Shadow Quality: Low; Model/Texture Detail: Low или Medium.\\n"
                "• Shader Detail и Particle Detail: Low; Ambient Occlusion: Off.\\n"
                "• Не используй неизвестные launch options и конфиги из случайных источников.\\n"
                "• Сравни средний FPS и 1% low на одной карте."
            ),
            "Roblox": (
                "ROBLOX — ПРИОРИТЕТ: ПЛАВНОСТЬ\\n\\n"
                "• В настройках игры переключи Graphics Mode на Manual.\\n"
                "• Начни с Graphics Quality 3–5 и поднимай постепенно.\\n"
                "• Закрой тяжёлые фоновые приложения.\\n"
                "• Проверяй FPS в одном и том же игровом режиме: разные Roblox-игры "
                "имеют разную нагрузку и ограничения FPS.\\n"
                "• Не скачивай сторонние FPS unlocker и модифицированные клиенты."
            ),
            "Dota 2": (
                "DOTA 2 — ПРИОРИТЕТ: СТАБИЛЬНОСТЬ В МАССОВЫХ СРАЖЕНИЯХ\\n\\n"
                "• Используй полноэкранный режим.\\n"
                "• Снизь тени, эффекты, качество текстур и сглаживание.\\n"
                "• Отключи V-Sync, если важнее минимальная задержка.\\n"
                "• Сравни Vulkan и DirectX 11, если оба доступны: оставь более стабильный вариант.\\n"
                "• Проверяй производительность в одинаковой сцене, особенно во время командных боёв."
            )
        }
        text = profiles.get(self.game_var.get(), profiles["Fortnite"])
        self.game_profile_text.configure(state="normal")
        self.game_profile_text.delete("1.0", "end")
        self.game_profile_text.insert("1.0", text.replace("\\n", "\n"))
        self.game_profile_text.configure(state="disabled")

    def open_fortnite_config(self):
        folder = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "FortniteGame" / "Saved" / "Config" / "WindowsClient"
        if folder.exists():
            try:
                os.startfile(str(folder))
            except Exception as exc:
                messagebox.showerror("REDLINE", f"Не удалось открыть папку: {exc}")
        else:
            messagebox.showinfo("REDLINE", "Папка конфигурации Fortnite пока не найдена. Запусти игру хотя бы один раз.")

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
        # Отменяем прошлый таймер, чтобы кнопка не создавала новые циклы.
        if getattr(self, "monitor_job", None):
            self.root.after_cancel(self.monitor_job)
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

        # Видеокарту определяем один раз и в фоне, чтобы окно не зависало.
        if not hasattr(self, "gpu_name"):
            self.gpu_name = None

            def detect_gpu():
                r = run_command(["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_VideoController | Select-Object -First 1 -ExpandProperty Name)"])
                name = r.stdout.strip() if r and r.returncode == 0 and r.stdout else ""
                self.gpu_name = name or "Не определён"

            threading.Thread(target=detect_gpu, daemon=True).start()
        self.monitor_labels["gpu"].configure(text=(self.gpu_name or "Определяется...")[:55])
        self.monitor_job = self.root.after(4000, self.refresh_monitor)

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
