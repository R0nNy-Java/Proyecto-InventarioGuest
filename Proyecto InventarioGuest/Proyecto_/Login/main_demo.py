import tkinter as tk
from pathlib import Path
from ui.login import LoginFrame
from core.storage import ensure_seed_data
from ui.styles import apply_theme
from ui.utils import center_window
from core.security import ensure_admin_exists
from core.storage import load_users

def main():
    ensure_admin_exists()

def on_login(user):
    from tkinter import messagebox
    try:
        # Abrir menú según el rol (ADMIN, JEFE_BODEGA, AUXILIAR)
        role = (user.get('role') or '').upper().replace(' ', '_').replace('-', '_')
        if role == 'ADMIN':
            from ui.menu_admin import MenuAdmin
            MenuAdmin(user, root)
        elif role in ('JEFE_BODEGA', 'JEFE_DE_BODEGA'):
            from ui.menu_jefe import MenuJefe
            MenuJefe(user, root)
        elif role == 'AUXILIAR':
            from ui.menu_auxiliar import MenuAuxiliar
            MenuAuxiliar(user, root)
        else:
            messagebox.showerror('Acceso denegado', f'Rol no permitido: {role}')
            try:
                root.deiconify()
            except Exception:
                pass
    except Exception as e:
        import traceback
        messagebox.showerror('Error al abrir menú', traceback.format_exc())
        try:
            root.deiconify()
        except Exception:
            pass


if __name__ == '__main__':
    # Ensure seed data before launching UI
    ensure_seed_data()
    ensure_admin_exists()
    root = tk.Tk()
    root.title("Mi Aplicación")
    # tamaño de la ventana de inicio (más grande)
    w, h = 1024, 640
    root.resizable(False, False)
    center_window(root, width=w, height=h)

    # Load icon safely (try .ico first, fallback to .png via iconphoto)
    base = Path(__file__).resolve().parent
    ico = base / "data" / "app_icon.ico"
    png = base / "data" / "app_icon.png"
    try:
        if ico.exists():
            try:
                root.iconbitmap(str(ico))
            except Exception:
                pass
        elif png.exists():
            try:
                img = tk.PhotoImage(file=str(png))
                root.iconphoto(True, img)
                root._icon_img = img
            except Exception:
                pass
    except Exception:
        pass

    # root ya centrado por center_window

    apply_theme(root)
    LoginFrame(root, on_login=on_login).pack(expand=True, fill='both')

    

    def on_closing():
        try:
            root.destroy()
        except Exception:
            pass

    root.protocol("WM_DELETE_WINDOW", on_closing)

    try:
        root.mainloop()
    except KeyboardInterrupt:
        # Permitir terminar con Ctrl-C desde la consola
        pass
    finally:
        try:
            root.destroy()
        except Exception:
            pass

