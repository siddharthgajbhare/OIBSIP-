"""Task 3 - Random Password Generator (Advanced tier).

Run:  python password_generator.py          (GUI)
      python password_generator.py --cli    (Beginner command-line version)
Requires: pyperclip  (pip install pyperclip) for the clipboard button.
"""
import secrets
import string
import sys

AMBIGUOUS = set("0Ol1I|")
SYMBOLS = "!@#$%^&*()-_=+[]{};:,.<>?"
MIN_LENGTH = 8
MAX_LENGTH = 64


def build_pools(upper, lower, digits, symbols, exclude_ambiguous=False):
    pools = []
    if upper:
        pools.append(string.ascii_uppercase)
    if lower:
        pools.append(string.ascii_lowercase)
    if digits:
        pools.append(string.digits)
    if symbols:
        pools.append(SYMBOLS)
    if exclude_ambiguous:
        pools = ["".join(c for c in p if c not in AMBIGUOUS) for p in pools]
    return pools


def generate_password(length, upper=True, lower=True, digits=True, symbols=True,
                      exclude_ambiguous=False, rng=secrets):
    """Cryptographically secure password with >=1 char from every selected type."""
    if not MIN_LENGTH <= length <= MAX_LENGTH:
        raise ValueError(f"Length must be between {MIN_LENGTH} and {MAX_LENGTH}.")
    pools = build_pools(upper, lower, digits, symbols, exclude_ambiguous)
    if len(pools) < 2:
        raise ValueError("Select at least 2 character types.")
    chars = [rng.choice(p) for p in pools]               # guarantee one of each
    everything = "".join(pools)
    chars += [rng.choice(everything) for _ in range(length - len(chars))]
    # secure shuffle (Fisher-Yates using secrets)
    for i in range(len(chars) - 1, 0, -1):
        j = rng.randbelow(i + 1)
        chars[i], chars[j] = chars[j], chars[i]
    return "".join(chars)


def strength(password):
    """Return (label, score 0-100) from length and character diversity."""
    kinds = sum([any(c.isupper() for c in password),
                 any(c.islower() for c in password),
                 any(c.isdigit() for c in password),
                 any(not c.isalnum() for c in password)])
    score = min(len(password), 20) * 3 + kinds * 10        # max 100
    if len(password) < 10 or kinds < 3:
        label = "Weak" if score < 55 else "Medium"
    else:
        label = "Medium" if score < 80 else "Strong"
    return label, score


# ----------------------------- CLI (beginner) ------------------------------
def run_cli():
    print("=== Password Generator ===")
    while True:
        try:
            length = int(input(f"Length (min {MIN_LENGTH}): "))
            flags = [input(f"Include {n}? (y/n): ").strip().lower().startswith("y")
                     for n in ("uppercase", "lowercase", "numbers", "symbols")]
            print("Password:", generate_password(length, *flags))
        except ValueError as err:
            print("Error:", err if "Length" in str(err) or "Select" in str(err)
                  else "Please enter a whole number.")
            continue
        if not input("Generate another? (y/n): ").strip().lower().startswith("y"):
            break


# ----------------------------- GUI (advanced) ------------------------------
def run_gui():
    import tkinter as tk
    from tkinter import ttk
    try:
        import pyperclip
    except ImportError:
        pyperclip = None

    root = tk.Tk()
    root.title("Password Generator")
    root.resizable(False, False)
    frm = ttk.Frame(root, padding=14)
    frm.grid()

    length_var = tk.IntVar(value=16)
    ttk.Label(frm, text="Length:").grid(row=0, column=0, sticky="w")
    ttk.Spinbox(frm, from_=MIN_LENGTH, to=MAX_LENGTH, textvariable=length_var, width=5).grid(row=0, column=1, sticky="w")
    ttk.Scale(frm, from_=MIN_LENGTH, to=MAX_LENGTH, variable=length_var, length=220,
              command=lambda v: length_var.set(int(float(v)))).grid(row=0, column=2, padx=6)

    opts = {k: tk.BooleanVar(value=True) for k in ("upper", "lower", "digits", "symbols")}
    for i, (k, text) in enumerate([("upper", "Uppercase (A-Z)"), ("lower", "Lowercase (a-z)"),
                                   ("digits", "Numbers (0-9)"), ("symbols", "Symbols (!@#...)")]):
        ttk.Checkbutton(frm, text=text, variable=opts[k]).grid(row=1 + i // 2, column=i % 2 * 2, columnspan=2, sticky="w")
    ambiguous = tk.BooleanVar()
    ttk.Checkbutton(frm, text="Exclude ambiguous (0 O l 1 I)", variable=ambiguous).grid(row=3, column=0, columnspan=3, sticky="w")

    out = tk.StringVar()
    ttk.Entry(frm, textvariable=out, font=("Courier", 13), width=34, state="readonly").grid(row=5, column=0, columnspan=3, pady=8)
    bar = ttk.Progressbar(frm, length=300, maximum=100)
    bar.grid(row=6, column=0, columnspan=3)
    strength_lbl = ttk.Label(frm, text="Strength: -")
    strength_lbl.grid(row=7, column=0, columnspan=3)
    msg = ttk.Label(frm, text="", foreground="#b71c1c")
    msg.grid(row=8, column=0, columnspan=3)

    ttk.Label(frm, text="Last 5 (this session only):").grid(row=10, column=0, columnspan=3, sticky="w")
    hist = tk.Listbox(frm, height=5, width=44, font=("Courier", 10))
    hist.grid(row=11, column=0, columnspan=3)
    history = []

    def generate():
        try:
            pw = generate_password(int(length_var.get()), opts["upper"].get(), opts["lower"].get(),
                                   opts["digits"].get(), opts["symbols"].get(), ambiguous.get())
        except (ValueError, tk.TclError) as e:
            msg.config(text=str(e))
            return
        msg.config(text="")
        out.set(pw)
        label, score = strength(pw)
        bar["value"] = score
        strength_lbl.config(text=f"Strength: {label}")
        history.insert(0, pw)
        del history[5:]
        hist.delete(0, tk.END)
        for h in history:
            hist.insert(tk.END, h)
        if pyperclip:
            try:
                pyperclip.copy(pw)
                msg.config(text="Copied to clipboard", foreground="#2e7d32")
            except Exception:
                msg.config(text="Clipboard unavailable on this system", foreground="#b71c1c")

    def copy():
        if pyperclip and out.get():
            try:
                pyperclip.copy(out.get())
            except Exception:
                pass

    ttk.Button(frm, text="Generate", command=generate).grid(row=9, column=0, pady=6)
    ttk.Button(frm, text="Copy to Clipboard", command=copy).grid(row=9, column=1, columnspan=2)
    root.mainloop()


if __name__ == "__main__":
    run_cli() if "--cli" in sys.argv else run_gui()
