import tkinter as tk
from tkinter import messagebox
import json
import os

# Для звуків на Windows
try:
    import winsound
    SOUND_ENABLED = True
except ImportError:
    SOUND_ENABLED = False

SAVE_FILE = "savegame.json"

class HamsterCombat:
    def __init__(self, root):
        self.root = root
        self.root.title("🐹 HamsterCombat")
        self.root.geometry("500x600")
        self.root.configure(bg="#2e2e2e")

        # Гейм-дані
        self.coins = 0
        self.level = 1
        self.coins_per_click = 1
        self.upgrade_cost = 10
        self.total_clicks = 0
        self.autoclick_enabled = False
        self.boost_active = False

        # Завантаження збережених даних
        self.load_game()

        # --- Лейбли ---
        self.balance_label = tk.Label(root, text=f"Баланс: {self.coins} 🪙", font=("Arial", 16),
                                      bg="#2e2e2e", fg="white")
        self.balance_label.pack(pady=10)

        self.level_label = tk.Label(root, text=f"Рівень хом'яка: {self.level}", font=("Arial", 14),
                                    bg="#2e2e2e", fg="white")
        self.level_label.pack(pady=5)

        self.clicks_label = tk.Label(root, text=f"Загальна кількість кліків: {self.total_clicks}", font=("Arial", 12),
                                     bg="#2e2e2e", fg="white")
        self.clicks_label.pack(pady=5)

        # --- Кнопки ---
        self.click_button = tk.Button(root, text="Клікати на хом'яка 🐹", font=("Arial", 16), width=25, height=2,
                                      command=self.click, bg="#444444", fg="white", activebackground="#555555")
        self.click_button.pack(pady=10)

        self.upgrade_button = tk.Button(root, text=f"Апгрейд 🔼 ({self.upgrade_cost} монет)", font=("Arial", 16), width=25, height=2,
                                        command=self.upgrade, bg="#444444", fg="white", activebackground="#555555")
        self.upgrade_button.pack(pady=10)

        self.autoclick_button = tk.Button(root, text="Увімкнути автоклік (5 монет/сек)", font=("Arial", 14),
                                          command=self.toggle_autoclick, bg="#444444", fg="white", activebackground="#555555")
        self.autoclick_button.pack(pady=10)

        self.boost_button = tk.Button(root, text="Активувати буст (10 сек)", font=("Arial", 14),
                                      command=self.activate_boost, bg="#444444", fg="white", activebackground="#555555")
        self.boost_button.pack(pady=10)

        # --- Код ---
        self.code_label = tk.Label(root, text="Введи секретний код:", font=("Arial", 14),
                                   bg="#2e2e2e", fg="white")
        self.code_label.pack(pady=5)
        self.code_entry = tk.Entry(root, font=("Arial", 14), bg="#555555", fg="white", insertbackground="white")
        self.code_entry.pack(pady=5)
        self.code_button = tk.Button(root, text="Активувати код", font=("Arial", 14),
                                     command=self.activate_code, bg="#444444", fg="white", activebackground="#555555")
        self.code_button.pack(pady=10)

        # Запуск автокліку
        self.root.after(100, self.autoclick_loop)

        # Збереження гри при закритті
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    # --- Функції гри ---
    def click(self):
        coins_gained = self.coins_per_click * (2 if self.boost_active else 1)
        self.coins += coins_gained
        self.total_clicks += coins_gained
        self.update_labels()
        if SOUND_ENABLED:
            winsound.Beep(1000, 50)

    def upgrade(self):
        if self.coins >= self.upgrade_cost:
            self.coins -= self.upgrade_cost
            self.level += 1
            self.coins_per_click = int(self.coins_per_click * 1.5) + 1
            self.upgrade_cost = int(self.upgrade_cost * 2)
            self.update_labels()
            if SOUND_ENABLED:
                winsound.Beep(1500, 150)
        else:
            messagebox.showinfo("Недостатньо монет", f"Потрібно {self.upgrade_cost} монет, а у тебе {self.coins}.")

    def toggle_autoclick(self):
        self.autoclick_enabled = not self.autoclick_enabled
        status = "увімкнено" if self.autoclick_enabled else "вимкнено"
        self.autoclick_button.config(text=f"Автоклік {status}")

    def autoclick_loop(self):
        if self.autoclick_enabled:
            self.coins += self.level
            self.total_clicks += self.level
            self.update_labels()
        self.root.after(1000, self.autoclick_loop)

    def activate_boost(self):
        if self.boost_active:
            return
        self.boost_active = True
        self.boost_button.config(text="Буст активний!")
        self.root.after(10000, self.deactivate_boost)

    def deactivate_boost(self):
        self.boost_active = False
        self.boost_button.config(text="Активувати буст (10 сек)")

    def activate_code(self):
        code = self.code_entry.get()
        if code == "MONEY999B":
            amount = 999_000_000_000
            self.coins += amount
            self.total_clicks += amount
            messagebox.showinfo("Успіх!", f"🎉 Отримано {amount} монет!")
        elif code == "BOOST100B":
            amount = 100_000_000
            self.coins += amount
            self.total_clicks += amount
            messagebox.showinfo("Успіх!", f"🎉 Отримано {amount} монет!")
        elif code == "LEVELUP":
            self.level += 1
            self.coins_per_click = int(self.coins_per_click * 1.5) + 1
            messagebox.showinfo("Успіх!", f"🚀 Хом’як прокачаний! Рівень {self.level}, {self.coins_per_click} монет за клік")
        else:
            messagebox.showinfo("Помилка", "❌ Невідомий код.")
        self.update_labels()

    def update_labels(self):
        self.balance_label.config(text=f"Баланс: {self.coins} 🪙")
        self.level_label.config(text=f"Рівень хом'яка: {self.level}")
        self.clicks_label.config(text=f"Загальна кількість кліків: {self.total_clicks}")
        self.upgrade_button.config(text=f"Апгрейд 🔼 ({self.upgrade_cost} монет)")

    # --- Збереження та завантаження ---
    def save_game(self):
        data = {
            "coins": self.coins,
            "level": self.level,
            "coins_per_click": self.coins_per_click,
            "upgrade_cost": self.upgrade_cost,
            "total_clicks": self.total_clicks,
            "autoclick_enabled": self.autoclick_enabled
        }
        with open(SAVE_FILE, "w") as f:
            json.dump(data, f)

    def load_game(self):
        if os.path.exists(SAVE_FILE):
            with open(SAVE_FILE, "r") as f:
                data = json.load(f)
                self.coins = data.get("coins", 0)
                self.level = data.get("level", 1)
                self.coins_per_click = data.get("coins_per_click", 1)
                self.upgrade_cost = data.get("upgrade_cost", 10)
                self.total_clicks = data.get("total_clicks", 0)
                self.autoclick_enabled = data.get("autoclick_enabled", False)

    def on_close(self):
        self.save_game()
        self.root.destroy()

# --- Запуск гри ---
root = tk.Tk()
game = HamsterCombat(root)
root.mainloop()
