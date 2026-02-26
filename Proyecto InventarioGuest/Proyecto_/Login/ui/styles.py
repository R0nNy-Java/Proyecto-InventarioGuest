import tkinter as tk
from tkinter import ttk
from pathlib import Path
from core.settings import ASSETS_DIR

PRIMARY = "#00C389"  # Cordillera green     # Jira-like cyan
ACCENT = "#0ea5e9"   # cyan accent      # green accent
BG_DARK = "#062017"  # deep greenish background     # dark canvas
CARD = "#0b2a20"        # slate-900
TEXT = "#e5e7eb"        # slate-200

def apply_theme(root: tk.Tk):
    style = ttk.Style(root)
    try:
        style.theme_use('clam')
    except Exception:
        pass
    root.configure(bg=BG_DARK)
    style.configure("TFrame", background=BG_DARK)
    style.configure("Card.TFrame", background=CARD)
    style.configure("TLabel", background=BG_DARK, foreground=TEXT, font=("Segoe UI", 10))
    style.configure("Header.TLabel", background=BG_DARK, foreground=TEXT, font=("Segoe UI Black", 18))
    style.configure("Muted.TLabel", background=BG_DARK, foreground="#94a3b8")
    style.configure("Nav.TButton", font=("Segoe UI Semibold", 10), padding=(12,8))
    style.map("Nav.TButton", background=[("active", "#0f172a")])
    style.configure("Accent.TButton", foreground="#0b1220", background=ACCENT)
    style.map("Accent.TButton", background=[("active", "#16a34a")])
    style.configure("Danger.TButton", background="#ef4444", foreground="white")
    style.configure("Success.TLabel", foreground=ACCENT)
    style.configure("Danger.TLabel", foreground="#ef4444")

def _load_logo(max_h=64):
    # Try to load and scale a logo reasonably small
    import tkinter as tk
    from core.settings import ASSETS_DIR
    p = None
    for name in ("logotipo alternativo.png", "logo-cordillera-h.png", "images.jpeg"):
        cand = ASSETS_DIR / name
        if cand.exists():
            p = cand
            break
    if not p:
        return None
    # Prefer PIL for precise resize; fallback to subsample
    try:
        from PIL import Image, ImageTk  # optional
        img = Image.open(p)
        w, h = img.size
        if h > max_h:
            ratio = max_h / float(h)
            img = img.resize((int(w*ratio), max_h), Image.LANCZOS)
        return ImageTk.PhotoImage(img)
    except Exception:
        try:
            # Fallback: subsample by integer factor
            tkimg = tk.PhotoImage(file=str(p))
            h = tkimg.height()
            if h > max_h:
                factor = max(1, int(h // max_h))
                tkimg = tkimg.subsample(factor, factor)
            return tkimg
        except Exception:
            return None

def header_bar(parent: tk.Widget):
    bar = ttk.Frame(parent)
    bar.configure(style="TFrame")
    logo = _load_logo(60)
    if logo:
        lbl = ttk.Label(bar, image=logo)
        lbl.image = logo
        lbl.grid(row=0, column=0, padx=(10,8), pady=6, sticky="w")
    ttk.Label(bar, text="Inventario Guest", style="Header.TLabel").grid(row=0, column=1, sticky="w", pady=6)
    # keep the header compact
    bar.grid_columnconfigure(1, weight=1)
    return bar
    bar = ttk.Frame(parent)
    bar.configure(style="TFrame")
    # Try to load a logo if exists
    logo = None
    for name in ("logotipo alternativo.png", "logo-cordillera-h.png", "images.jpeg"):
        p = ASSETS_DIR / name
        if p.exists():
            try:
                logo = tk.PhotoImage(file=str(p))
                break
            except Exception:
                logo = None
    if logo:
        lbl = ttk.Label(bar, image=logo)
        lbl.image = logo
        lbl.grid(row=0, column=0, padx=(10,8), pady=6)
    ttk.Label(bar, text="Inventario Guest", style="Header.TLabel").grid(row=0, column=1, sticky="w", pady=6)
    return bar

def sidebar(parent: tk.Widget, items):
    side = ttk.Frame(parent, width=200)
    for i,(text, cmd) in enumerate(items):
        ttk.Button(side, text=text, style="Nav.TButton", command=cmd).pack(fill="x", padx=8, pady=(8 if i==0 else 4,4))
    return side


def tune_tables(root):
    style = ttk.Style(root)
    style.configure("Treeview", font=("Segoe UI", 11), rowheight=28, background="#0f1f18", fieldbackground="#0f1f18", foreground="#e5e7eb")
    style.configure("Treeview.Heading", font=("Segoe UI Semibold", 11))


def set_progress_color(pb: ttk.Progressbar, value: int):
    """Apply a color style depending on % (red <33, amber 33-65, green >=66)."""
    style = ttk.Style(pb)
    # Define styles (idempotent)
    try:
        style.configure("GG360.Green.Horizontal.TProgressbar", troughcolor=BG_DARK, background="#22c55e")
        style.configure("GG360.Amber.Horizontal.TProgressbar", troughcolor=BG_DARK, background="#f59e0b")
        style.configure("GG360.Red.Horizontal.TProgressbar", troughcolor=BG_DARK, background="#ef4444")
    except Exception:
        pass
    sty = "GG360.Red.Horizontal.TProgressbar"
    if value >= 66:
        sty = "GG360.Green.Horizontal.TProgressbar"
    elif value >= 33:
        sty = "GG360.Amber.Horizontal.TProgressbar"
    try:
        pb.configure(style=sty)
    except Exception:
        pass
