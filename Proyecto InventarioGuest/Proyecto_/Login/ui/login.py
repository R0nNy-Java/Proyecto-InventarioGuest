import tkinter as tk
from tkinter import ttk
from core import security
from core.security import admin_create_or_update, unlock_user
from core.validator import validate_password_policy, recuperar_usuario
from .dialogs import alert, error
from ui.utils import center_modal
from .styles import apply_theme
from core.tts import speak

class LoginFrame(ttk.Frame):
    def __init__(self, master, on_login):
        super().__init__(master, padding=20)
        self.master = master
        self.on_login = on_login
        self.build()

    def build(self):
        ttk.Label(self, text="Inventario Guest", style="Header.TLabel").grid(row=0, column=0, columnspan=2, pady=8)
        _, self.username = self._field("Usuario (username):", 1)
        _, self.password = self._field("Contraseña:", 2, show="*")

        btn = ttk.Button(self, text="Ingresar", command=self.try_login)
        btn.grid(row=3, column=0, columnspan=2, pady=6, sticky="ew")

        # links
        fr = ttk.Frame(self)
        ttk.Button(fr, text="Registrar usuario", command=self.open_register).grid(row=0, column=0, padx=5)
        ttk.Button(fr, text="¿Olvidó su contraseña?", command=self.open_recovery).grid(row=0, column=1, padx=5)
        ttk.Button(fr, text="Recuperar usuario", command=self.open_recover_user).grid(row=0, column=2, padx=5)
        ttk.Button(fr, text="Desbloquear usuario", command=self.open_unlock_user).grid(row=0, column=3, padx=5)
        fr.grid(row=4, column=0, columnspan=2, pady=4)

        self.columnconfigure(1, weight=1)
        self.username.focus_set()

    def _field(self, label, row, show=None):
        ttk.Label(self, text=label).grid(row=row, column=0, sticky="w", padx=4, pady=4)
        e = ttk.Entry(self, width=32, show=show)
        e.grid(row=row, column=1, sticky="ew", padx=4, pady=4)
        return None, e

    def try_login(self):
        u = self.username.get().strip()
        p = self.password.get()
        ok, msg, user = security.authenticate(u, p)
        if ok:
            speak("Bienvenido " + user["username"])
            self.on_login(user)
        else:
            error("Error de acceso", msg)

    def open_register(self):
        RegisterDialog(self.master)

    def open_change(self):
        ChangePasswordDialog(self.master)

    def open_recovery(self):
        RecoveryDialog(self.master)

    def open_recover_user(self):
        RecoverUserDialog(self.master)

    def open_unlock_user(self):
        UnlockUserDialog(self.master)

class ChangePasswordDialog(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Cambiar contraseña")
        self.resizable(False, False)
        center_modal(self)
        ttk.Label(self, text="Usuario:").grid(row=0, column=0, sticky="e", padx=6, pady=6)
        self.u = ttk.Entry(self); self.u.grid(row=0, column=1, padx=6, pady=6)
        ttk.Label(self, text="Actual:").grid(row=1, column=0, sticky="e", padx=6, pady=6)
        self.c = ttk.Entry(self, show="*"); self.c.grid(row=1, column=1, padx=6, pady=6)
        ttk.Label(self, text="Nueva:").grid(row=2, column=0, sticky="e", padx=6, pady=6)
        self.n = ttk.Entry(self, show="*"); self.n.grid(row=2, column=1, padx=6, pady=6)
        ttk.Button(self, text="Cambiar", command=self._do).grid(row=3, column=0, columnspan=2, pady=8, sticky="ew")
        ttk.Button(self, text="Cancelar", command=self.destroy).grid(row=4, column=0, columnspan=2, pady=4, sticky="ew")

    def _do(self):
        valid, msg = validate_password_policy(self.n.get())
        if not valid:
            return error("Política de contraseña", msg)
        ok, m = security.change_password(self.u.get().strip(), self.c.get(), self.n.get())
        (alert if ok else error)("Resultado", m)
        if ok: self.destroy()

class RecoveryDialog(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Recuperación de contraseña")
        self.resizable(False, False)
        center_modal(self)
        ttk.Label(self, text="Usuario:").grid(row=0, column=0, sticky="e", padx=6, pady=6)
        self.u = ttk.Entry(self); self.u.grid(row=0, column=1, padx=6, pady=6)
        ttk.Button(self, text="Enviar código", command=self._send).grid(row=1, column=0, columnspan=2, pady=6, sticky="ew")
        ttk.Label(self, text="Código:").grid(row=2, column=0, sticky="e", padx=6, pady=6)
        self.code = ttk.Entry(self); self.code.grid(row=2, column=1, padx=6, pady=6)
        ttk.Label(self, text="Nueva contraseña:").grid(row=3, column=0, sticky="e", padx=6, pady=6)
        self.newp = ttk.Entry(self, show="*"); self.newp.grid(row=3, column=1, padx=6, pady=6)
        ttk.Button(self, text="Restablecer", command=self._reset).grid(row=4, column=0, columnspan=2, pady=6, sticky="ew")

    def _send(self):
        ok, m = security.send_recovery_code(self.u.get().strip())
        (alert if ok else error)("Recuperación", m)

    def _reset(self):
        from core.validator import validate_password_policy
        valid, msg = validate_password_policy(self.newp.get())
        if not valid:
            return error("Política de contraseña", msg)
        ok, m = security.reset_password_with_code(self.u.get().strip(), self.code.get().strip(), self.newp.get())
        (alert if ok else error)("Resultado", m)
        if ok: self.destroy()


class RecoverUserDialog(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Recuperar usuario")
        self.resizable(False, False)
        center_modal(self)
        ttk.Label(self, text="Email:").grid(row=0, column=0, sticky="e", padx=6, pady=6)
        self.email = ttk.Entry(self); self.email.grid(row=0, column=1, padx=6, pady=6)
        ttk.Button(self, text="Buscar", command=self._buscar).grid(row=1, column=0, columnspan=2, pady=6, sticky="ew")
        ttk.Button(self, text="Cancelar", command=self.destroy).grid(row=2, column=0, columnspan=2, pady=4, sticky="ew")

    def _buscar(self):
        ok, res = recuperar_usuario(self.email.get().strip())
        if ok:
            alert("Usuario encontrado", f"El nombre de usuario es: {res}")
            self.destroy()
        else:
            error("Recuperar usuario", res)


class UnlockUserDialog(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Desbloquear usuario")
        self.resizable(False, False)
        center_modal(self)
        ttk.Label(self, text="Usuario (username):").grid(row=0, column=0, sticky="e", padx=6, pady=6)
        self.u = ttk.Entry(self); self.u.grid(row=0, column=1, padx=6, pady=6)
        ttk.Button(self, text="Desbloquear", command=self._do).grid(row=1, column=0, columnspan=2, pady=6, sticky="ew")
        ttk.Button(self, text="Cancelar", command=self.destroy).grid(row=2, column=0, columnspan=2, pady=4, sticky="ew")

    def _do(self):
        username = self.u.get().strip()
        if not username:
            return error("Validación", "Ingrese el nombre de usuario.")
        ok, msg = unlock_user(username)
        (alert if ok else error)("Desbloqueo", msg)
        if ok:
            self.destroy()


class RegisterDialog(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Registrar usuario")
        self.resizable(False, False)
        center_modal(self)
        ttk.Label(self, text="Nombre:").grid(row=0, column=0, sticky="e", padx=8, pady=8)
        self.nombre = ttk.Entry(self, width=32); self.nombre.grid(row=0, column=1, padx=8, pady=8, sticky="ew")
        ttk.Label(self, text="Apellido:").grid(row=1, column=0, sticky="e", padx=8, pady=8)
        self.apellido = ttk.Entry(self, width=32); self.apellido.grid(row=1, column=1, padx=8, pady=8, sticky="ew")
        ttk.Label(self, text="Teléfono:").grid(row=2, column=0, sticky="e", padx=8, pady=8)
        self.telefono = ttk.Entry(self, width=32); self.telefono.grid(row=2, column=1, padx=8, pady=8, sticky="ew")
        ttk.Label(self, text="Usuario (username):").grid(row=3, column=0, sticky="e", padx=8, pady=8)
        self.u = ttk.Entry(self, width=32); self.u.grid(row=3, column=1, padx=8, pady=8, sticky="ew")
        ttk.Label(self, text="Email:").grid(row=4, column=0, sticky="e", padx=8, pady=8)
        self.e = ttk.Entry(self, width=32); self.e.grid(row=4, column=1, padx=8, pady=8, sticky="ew")
        ttk.Label(self, text="Cédula:").grid(row=5, column=0, sticky="e", padx=8, pady=8)
        self.ced = ttk.Entry(self, width=32); self.ced.grid(row=5, column=1, padx=8, pady=8, sticky="ew")
        ttk.Label(self, text="Contraseña:").grid(row=6, column=0, sticky="e", padx=8, pady=8)
        self.p1 = ttk.Entry(self, show="*", width=32); self.p1.grid(row=6, column=1, padx=8, pady=8, sticky="ew")
        ttk.Label(self, text="Confirmar contraseña:").grid(row=7, column=0, sticky="e", padx=8, pady=8)
        self.p2 = ttk.Entry(self, show="*", width=32); self.p2.grid(row=7, column=1, padx=8, pady=8, sticky="ew")
        btns = ttk.Frame(self); btns.grid(row=8, column=0, columnspan=2, pady=(6,10))
        ttk.Button(btns, text="💾 Registrar", command=self._do).pack(side="left", padx=6)
        ttk.Button(btns, text="✖️ Cancelar", command=self.destroy).pack(side="left", padx=6)
        self.columnconfigure(1, weight=1)
        self.u.focus_set()

    def _do(self):
        from core.validator import validate_password_policy
        nombre = self.nombre.get().strip()
        apellido = self.apellido.get().strip()
        telefono = self.telefono.get().strip()
        user = self.u.get().strip()
        email = self.e.get().strip()
        cedula = self.ced.get().strip()
        p1 = self.p1.get()
        p2 = self.p2.get()
        if not user or not p1 or not p2:
            return error("Validación", "Complete usuario y contraseñas.")
        if p1 != p2:
            return error("Validación", "Las contraseñas no coinciden.")
        ok, msg = validate_password_policy(p1)
        if not ok:
            return error("Política de contraseña", msg)
        data = {"username": user, "nombre": nombre, "apellido": apellido, "telefono": telefono, "email": email, "cedula": cedula, "role": "AUXILIAR", "password_plain": p1}
        ok2, msg2 = admin_create_or_update(data)
        (alert if ok2 else error)("Registro", msg2)
        if ok2:
            self.destroy()
