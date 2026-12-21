"""Task 2 - BMI Calculator (Advanced tier: tkinter GUI + SQLite + matplotlib).

Run:  python bmi_calculator.py
Requires: matplotlib  (pip install matplotlib).  tkinter and sqlite3 ship with Python.
Use --cli for the Beginner command-line version.
"""
import sqlite3
import sys
from datetime import datetime

DB_FILE = "bmi_records.db"


# ----------------------------- core logic ---------------------------------
def calculate_bmi(weight_kg: float, height_m: float) -> float:
    return weight_kg / (height_m ** 2)


def classify(bmi: float) -> str:
    if bmi < 18.5:
        return "Underweight"
    if bmi < 25:
        return "Normal"
    if bmi < 30:
        return "Overweight"
    return "Obese"


def parse_positive(text: str, label: str) -> float:
    """Return a positive float or raise ValueError with a helpful message."""
    try:
        value = float(text.strip())
    except (ValueError, AttributeError):
        raise ValueError(f"{label} must be a number (e.g. 70 or 1.75).")
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError(f"{label} must be a real number.")
    if value <= 0:
        raise ValueError(f"{label} must be greater than zero.")
    return value


# ----------------------------- database -----------------------------------
class BMIDatabase:
    def __init__(self, path=DB_FILE):
        self.path = path
        self._init()

    def _connect(self):
        return sqlite3.connect(self.path)

    def _init(self):
        with self._connect() as con:
            con.execute(
                """CREATE TABLE IF NOT EXISTS records (
                       id INTEGER PRIMARY KEY AUTOINCREMENT,
                       user TEXT NOT NULL,
                       weight REAL NOT NULL,
                       height REAL NOT NULL,
                       bmi REAL NOT NULL,
                       category TEXT NOT NULL,
                       created TEXT NOT NULL)"""
            )

    def add(self, user, weight, height, bmi, category):
        with self._connect() as con:
            con.execute(
                "INSERT INTO records (user, weight, height, bmi, category, created)"
                " VALUES (?,?,?,?,?,?)",
                (user, weight, height, bmi, category,
                 datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            )

    def users(self):
        with self._connect() as con:
            return [r[0] for r in con.execute(
                "SELECT DISTINCT user FROM records ORDER BY user COLLATE NOCASE")]

    def history(self, user):
        with self._connect() as con:
            return con.execute(
                "SELECT created, weight, height, bmi, category FROM records"
                " WHERE user = ? ORDER BY created, id", (user,)).fetchall()


# ----------------------------- CLI (beginner) ------------------------------
def run_cli():
    print("=== BMI Calculator ===")
    while True:
        try:
            weight = parse_positive(input("Weight (kg): "), "Weight")
            height = parse_positive(input("Height (m): "), "Height")
            break
        except ValueError as err:
            print("Error:", err)
    bmi = calculate_bmi(weight, height)
    print(f"Your BMI is {bmi:.2f} -> {classify(bmi)}")


# ----------------------------- GUI (advanced) ------------------------------
COLORS = {"Underweight": "#1e88e5", "Normal": "#2e7d32",
          "Overweight": "#ef6c00", "Obese": "#c62828"}


def run_gui():
    import tkinter as tk
    from tkinter import messagebox, ttk
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

    db = BMIDatabase()
    root = tk.Tk()
    root.title("BMI Calculator")
    root.resizable(False, False)

    frm = ttk.Frame(root, padding=14)
    frm.grid()

    ttk.Label(frm, text="User name:").grid(row=0, column=0, sticky="w", pady=3)
    user_var = tk.StringVar()
    user_box = ttk.Combobox(frm, textvariable=user_var, values=[], width=22)
    user_box.grid(row=0, column=1, pady=3)

    ttk.Label(frm, text="Weight (kg):").grid(row=1, column=0, sticky="w", pady=3)
    weight_var = tk.StringVar()
    ttk.Entry(frm, textvariable=weight_var, width=25).grid(row=1, column=1)

    ttk.Label(frm, text="Height (m):").grid(row=2, column=0, sticky="w", pady=3)
    height_var = tk.StringVar()
    ttk.Entry(frm, textvariable=height_var, width=25).grid(row=2, column=1)

    result_lbl = tk.Label(frm, text="Enter details and press Calculate",
                          font=("Arial", 13, "bold"), width=34, height=2)
    result_lbl.grid(row=4, column=0, columnspan=2, pady=8)

    fig = Figure(figsize=(5, 2.8), dpi=90)
    ax = fig.add_subplot(111)
    canvas = FigureCanvasTkAgg(fig, master=frm)
    canvas.get_tk_widget().grid(row=6, column=0, columnspan=2)

    def refresh_users():
        try:
            user_box["values"] = db.users()
        except sqlite3.Error as e:
            messagebox.showerror("Database error", f"Could not read users:\n{e}")

    def draw_graph(user):
        ax.clear()
        try:
            rows = db.history(user)
        except sqlite3.Error as e:
            messagebox.showerror("Database error", f"Could not read history:\n{e}")
            return
        if not rows:
            ax.set_title("No records for this user yet")
        else:
            labels = [r[0][5:16] for r in rows]
            values = [r[3] for r in rows]
            ax.plot(range(len(values)), values, marker="o", color="#1565c0")
            ax.axhspan(18.5, 24.9, color="#2e7d32", alpha=0.12)
            ax.set_xticks(range(len(values)))
            ax.set_xticklabels(labels, rotation=30, ha="right", fontsize=7)
            ax.set_ylabel("BMI")
            ax.set_title(f"BMI trend - {user}")
        fig.tight_layout()
        canvas.draw()

    def calculate():
        user = user_var.get().strip()
        if not user:
            messagebox.showwarning("Missing name", "Please enter a user name.")
            return
        try:
            weight = parse_positive(weight_var.get(), "Weight")
            height = parse_positive(height_var.get(), "Height")
        except ValueError as err:
            messagebox.showerror("Invalid input", str(err))
            return
        bmi = calculate_bmi(weight, height)
        cat = classify(bmi)
        result_lbl.config(text=f"BMI {bmi:.2f} - {cat}", bg=COLORS[cat], fg="white")
        try:
            db.add(user, weight, height, bmi, cat)
        except sqlite3.Error as e:
            messagebox.showerror("Database error", f"Could not save the record:\n{e}")
        refresh_users()
        draw_graph(user)

    def on_user_selected(_event=None):
        draw_graph(user_var.get().strip())

    user_box.bind("<<ComboboxSelected>>", on_user_selected)
    ttk.Button(frm, text="Calculate", command=calculate).grid(row=3, column=0, columnspan=2, pady=6)
    ttk.Button(frm, text="Show history graph", command=on_user_selected).grid(row=5, column=0, columnspan=2)

    refresh_users()
    root.mainloop()


if __name__ == "__main__":
    run_cli() if "--cli" in sys.argv else run_gui()
