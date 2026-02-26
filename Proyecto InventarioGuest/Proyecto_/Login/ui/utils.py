import tkinter as tk

def center_window(win: tk.Toplevel | tk.Tk, width: int | None = None, height: int | None = None):
    try:
        win.update_idletasks()
        if width is None:
            w = win.winfo_width()
            if w <= 1:
                w = win.winfo_reqwidth()
        else:
            w = int(width)
        if height is None:
            h = win.winfo_height()
            if h <= 1:
                h = win.winfo_reqheight()
        else:
            h = int(height)
        # fallback (tamaño por defecto para ventanas principales)
        if not w or not h:
            w, h = 900, 600
        x = (win.winfo_screenwidth() // 2) - (w // 2)
        y = (win.winfo_screenheight() // 2) - (h // 2)
        win.geometry(f"{w}x{h}+{x}+{y}")
    except Exception:
        pass

def maximize_root(root: tk.Tk):
    try:
        root.state('zoomed')   # Windows
    except Exception:
        pass
    try:
        root.attributes('-zoomed', True)  # Linux (GNOME)
    except Exception:
        pass


def center_modal(win: tk.Toplevel, min_w=700, min_h=460):
    try:
        win.update_idletasks()
        w = max(min_w, win.winfo_reqwidth() + 40)
        h = max(min_h, win.winfo_reqheight() + 20)
        x = (win.winfo_screenwidth() // 2) - (w // 2)
        y = (win.winfo_screenheight() // 2) - (h // 2)
        win.geometry(f"{w}x{h}+{x}+{y}")
        try:
            win.minsize(min_w, min_h)
        except Exception:
            pass
        try:
            win.transient(win.master)
            win.grab_set()
        except Exception:
            pass
    except Exception:
        pass
