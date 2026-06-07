#!/usr/bin/env python3
"""
PassForge GUI — Professional Password Generator
Built with tkinter (no extra dependencies)
"""

import tkinter as tk
import random
import string
import pyperclip

# ── Theme ─────────────────────────────────────────────────────
BG      = "#0f0f13"
SURFACE = "#1a1a22"
SURFACE2= "#22222e"
BORDER  = "#2e2e3e"
ACCENT  = "#7c5ef5"
GREEN   = "#4cde80"
RED     = "#ff5e5e"
YELLOW  = "#f5c842"
TEXT    = "#f0f0f0"
MUTED   = "#6b6b80"

FONT_MAIN = ("Courier New", 11)
FONT_BOLD = ("Courier New", 11, "bold")
FONT_SM   = ("Courier New", 9)
FONT_LG   = ("Courier New", 28, "bold")
FONT_H1   = ("Courier New", 16, "bold")


# ── Strength logic ────────────────────────────────────────────
def get_strength(pwd):
    score = 0
    if len(pwd) >= 8:  score += 1
    if len(pwd) >= 12: score += 1
    if len(pwd) >= 16: score += 1
    if any(c.islower() for c in pwd): score += 1
    if any(c.isupper() for c in pwd): score += 1
    if any(c.isdigit() for c in pwd): score += 1
    if any(c in string.punctuation for c in pwd): score += 1

    if score <= 3:   return "Weak",   RED,    1
    elif score <= 5: return "Fair",   YELLOW, 2
    elif score <= 6: return "Strong", GREEN,  3
    else:            return "Vault-grade", ACCENT, 4


# ── App ───────────────────────────────────────────────────────
class PassForgeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PassForge")
        self.root.geometry("560x680")
        self.root.minsize(480, 580)
        self.root.configure(bg=BG)
        self.root.resizable(True, True)

        self.history = []
        self._build_ui()

    def _build_ui(self):
        # ── Header ──
        hdr = tk.Frame(self.root, bg=BG)
        hdr.pack(fill="x", padx=28, pady=(28, 4))

        tk.Label(hdr, text="Pass", font=("Courier New", 20, "bold"),
                 bg=BG, fg=TEXT).pack(side="left")
        tk.Label(hdr, text="Forge", font=("Courier New", 20, "bold"),
                 bg=BG, fg=ACCENT).pack(side="left")
        tk.Label(hdr, text="Generate secure passwords instantly",
                 font=FONT_SM, bg=BG, fg=MUTED).pack(side="right", anchor="s", pady=6)

        # ── Divider ──
        tk.Frame(self.root, bg=BORDER, height=1).pack(fill="x", padx=28, pady=(8, 20))

        # ── Length slider ──
        ctrl = tk.Frame(self.root, bg=BG)
        ctrl.pack(fill="x", padx=28)

        top_row = tk.Frame(ctrl, bg=BG)
        top_row.pack(fill="x")
        tk.Label(top_row, text="Password Length", font=FONT_BOLD,
                 bg=BG, fg=TEXT).pack(side="left")
        self.len_lbl = tk.Label(top_row, text="16", font=FONT_BOLD,
                                bg=BG, fg=ACCENT)
        self.len_lbl.pack(side="right")

        self.length_var = tk.IntVar(value=16)
        slider = tk.Scale(ctrl, from_=4, to=64, orient="horizontal",
                          variable=self.length_var, command=self._on_slider,
                          bg=BG, fg=MUTED, troughcolor=SURFACE2,
                          activebackground=ACCENT, highlightthickness=0,
                          sliderrelief="flat", bd=0, showvalue=False)
        slider.pack(fill="x", pady=(6, 0))

        # ── Options ──
        opt_frame = tk.Frame(self.root, bg=BG)
        opt_frame.pack(fill="x", padx=28, pady=(16, 0))

        tk.Label(opt_frame, text="Include", font=FONT_BOLD,
                 bg=BG, fg=TEXT).pack(anchor="w", pady=(0, 8))

        self.use_upper  = self._checkbox(opt_frame, "Uppercase  (A–Z)", True)
        self.use_lower  = self._checkbox(opt_frame, "Lowercase  (a–z)", True)
        self.use_digits = self._checkbox(opt_frame, "Numbers    (0–9)", True)
        self.use_sym    = self._checkbox(opt_frame, "Symbols    (!@#$...)", True)

        # ── Generate button ──
        tk.Button(self.root, text="⚡  Generate Password", font=FONT_BOLD,
                  bg=ACCENT, fg=TEXT, relief="flat", bd=0,
                  padx=24, pady=14, cursor="hand2",
                  activebackground="#6348d4", activeforeground=TEXT,
                  command=self.generate).pack(fill="x", padx=28, pady=(20, 0))

        # ── Output box ──
        out_frame = tk.Frame(self.root, bg=SURFACE, highlightthickness=1,
                             highlightbackground=BORDER)
        out_frame.pack(fill="x", padx=28, pady=(16, 0))

        out_inner = tk.Frame(out_frame, bg=SURFACE)
        out_inner.pack(fill="x", padx=16, pady=14)

        self.pwd_var = tk.StringVar(value="")
        self.pwd_lbl = tk.Label(out_inner, textvariable=self.pwd_var,
                                font=("Courier New", 14, "bold"),
                                bg=SURFACE, fg=ACCENT,
                                wraplength=440, justify="center")
        self.pwd_lbl.pack(fill="x", pady=(0, 10))

        btn_row = tk.Frame(out_inner, bg=SURFACE)
        btn_row.pack(fill="x")

        self.copy_btn = tk.Button(btn_row, text="📋 Copy", font=FONT_SM,
                                  bg=SURFACE2, fg=TEXT, relief="flat", bd=0,
                                  padx=14, pady=7, cursor="hand2",
                                  activebackground=BORDER, activeforeground=ACCENT,
                                  command=self.copy_password)
        self.copy_btn.pack(side="left", padx=(0, 8))

        tk.Button(btn_row, text="🔄 Regenerate", font=FONT_SM,
                  bg=SURFACE2, fg=TEXT, relief="flat", bd=0,
                  padx=14, pady=7, cursor="hand2",
                  activebackground=BORDER, activeforeground=ACCENT,
                  command=self.generate).pack(side="left")

        # ── Strength bar ──
        str_frame = tk.Frame(self.root, bg=BG)
        str_frame.pack(fill="x", padx=28, pady=(12, 0))

        str_top = tk.Frame(str_frame, bg=BG)
        str_top.pack(fill="x")
        tk.Label(str_top, text="Strength", font=FONT_SM,
                 bg=BG, fg=MUTED).pack(side="left")
        self.str_lbl = tk.Label(str_top, text="—", font=FONT_SM,
                                bg=BG, fg=MUTED)
        self.str_lbl.pack(side="right")

        self.str_canvas = tk.Canvas(str_frame, height=6, bg=BORDER,
                                    highlightthickness=0, bd=0)
        self.str_canvas.pack(fill="x", pady=(6, 0))
        self.str_bar = self.str_canvas.create_rectangle(0, 0, 0, 6,
                                                        fill=ACCENT, width=0)

        # ── History ──
        tk.Label(self.root, text="Recent", font=FONT_BOLD,
                 bg=BG, fg=TEXT).pack(anchor="w", padx=28, pady=(20, 6))

        hist_outer = tk.Frame(self.root, bg=BG)
        hist_outer.pack(fill="both", expand=True, padx=28, pady=(0, 20))

        hcanvas = tk.Canvas(hist_outer, bg=BG, highlightthickness=0, bd=0)
        hscroll = tk.Scrollbar(hist_outer, orient="vertical", command=hcanvas.yview)
        hcanvas.configure(yscrollcommand=hscroll.set)
        hscroll.pack(side="right", fill="y")
        hcanvas.pack(side="left", fill="both", expand=True)

        self.hist_frame = tk.Frame(hcanvas, bg=BG)
        self.hist_win = hcanvas.create_window((0, 0), window=self.hist_frame, anchor="nw")
        self.hist_frame.bind("<Configure>",
            lambda e: hcanvas.configure(scrollregion=hcanvas.bbox("all")))
        hcanvas.bind("<Configure>",
            lambda e: hcanvas.itemconfig(self.hist_win, width=e.width))
        self.hcanvas = hcanvas

    def _checkbox(self, parent, label, default):
        var = tk.BooleanVar(value=default)
        row = tk.Frame(parent, bg=BG)
        row.pack(fill="x", pady=3)

        cb = tk.Checkbutton(row, variable=var, text=label,
                            font=FONT_SM, bg=BG, fg=TEXT,
                            selectcolor=SURFACE2, activebackground=BG,
                            activeforeground=ACCENT,
                            highlightthickness=0, bd=0, cursor="hand2")
        cb.pack(side="left")
        return var

    def _on_slider(self, val):
        self.len_lbl.config(text=val)

    # ── Logic ─────────────────────────────────────────────────
    def generate(self):
        charset = ""
        if self.use_upper.get():  charset += string.ascii_uppercase
        if self.use_lower.get():  charset += string.ascii_lowercase
        if self.use_digits.get(): charset += string.digits
        if self.use_sym.get():    charset += string.punctuation

        if not charset:
            self.toast("Select at least one character type!"); return

        length = self.length_var.get()

        # Guarantee at least one of each selected type
        pwd_chars = []
        if self.use_upper.get():  pwd_chars.append(random.choice(string.ascii_uppercase))
        if self.use_lower.get():  pwd_chars.append(random.choice(string.ascii_lowercase))
        if self.use_digits.get(): pwd_chars.append(random.choice(string.digits))
        if self.use_sym.get():    pwd_chars.append(random.choice(string.punctuation))

        remaining = length - len(pwd_chars)
        pwd_chars += random.choices(charset, k=remaining)
        random.shuffle(pwd_chars)
        password = "".join(pwd_chars)

        self.pwd_var.set(password)

        # Strength
        label, color, level = get_strength(password)
        self.str_lbl.config(text=label, fg=color)
        self.str_canvas.update_idletasks()
        w = self.str_canvas.winfo_width()
        fill_w = int(w * (level / 4))
        self.str_canvas.coords(self.str_bar, 0, 0, fill_w, 6)
        self.str_canvas.itemconfig(self.str_bar, fill=color)

        # History
        self.history.insert(0, password)
        self.history = self.history[:8]
        self._render_history()

    def copy_password(self):
        pwd = self.pwd_var.get()
        if not pwd: return
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(pwd)
            self.copy_btn.config(text="✓ Copied!", fg=GREEN)
            self.root.after(2000, lambda: self.copy_btn.config(text="📋 Copy", fg=TEXT))
        except Exception:
            self.toast("Could not copy — try manually")

    def _render_history(self):
        for w in self.hist_frame.winfo_children():
            w.destroy()

        if not self.history:
            tk.Label(self.hist_frame, text="No history yet.",
                     font=FONT_SM, bg=BG, fg=MUTED, pady=10).pack()
            return

        for pwd in self.history:
            row = tk.Frame(self.hist_frame, bg=SURFACE, highlightthickness=1,
                           highlightbackground=BORDER)
            row.pack(fill="x", pady=(0, 6))

            inner = tk.Frame(row, bg=SURFACE)
            inner.pack(fill="x", padx=12, pady=8)

            tk.Label(inner, text=pwd, font=("Courier New", 10),
                     bg=SURFACE, fg=MUTED, anchor="w").pack(side="left", fill="x", expand=True)

            def copy_this(p=pwd):
                self.root.clipboard_clear()
                self.root.clipboard_append(p)
                self.toast(f"Copied!")

            tk.Button(inner, text="Copy", font=FONT_SM,
                      bg=SURFACE2, fg=MUTED, relief="flat", bd=0,
                      padx=8, pady=4, cursor="hand2",
                      activebackground=BORDER, activeforeground=ACCENT,
                      command=copy_this).pack(side="right")

    def toast(self, msg):
        if hasattr(self, "_toast") and self._toast.winfo_exists():
            self._toast.destroy()
        tw = tk.Toplevel(self.root)
        tw.overrideredirect(True)
        tw.attributes("-topmost", True)
        tw.configure(bg=SURFACE2)
        tk.Label(tw, text=f"  {msg}  ", font=FONT_SM,
                 bg=SURFACE2, fg=TEXT, pady=10).pack()
        self.root.update_idletasks()
        rx = self.root.winfo_x() + self.root.winfo_width() // 2
        ry = self.root.winfo_y() + self.root.winfo_height() - 60
        tw.geometry(f"+{rx - 80}+{ry}")
        self._toast = tw
        self.root.after(2200, tw.destroy)


# ── Entry point ───────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app  = PassForgeApp(root)
    root.mainloop()