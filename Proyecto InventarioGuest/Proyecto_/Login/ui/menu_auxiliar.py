import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime
from core.storage import load_products, save_products, load_movements, save_movements
from .utils import center_window
from core.ids import new_id

class MenuAuxiliar:
    def __init__(self, user, login_window):
        self.user = user
        self.user_id = user['id']
        self.nombre = user.get('nombre', user['username'])
        self.login_window = login_window
        self.window = tk.Toplevel(self.login_window if self.login_window is not None else None)
        self.window.title('Panel Auxiliar')
        center_window(self.window, width=900, height=600)
        try:
            if self.login_window:
                self.login_window.withdraw()
                self.window.transient(self.login_window)
        except Exception:
            pass
        self.window.protocol('WM_DELETE_WINDOW', self.cerrar)
        self.window.focus_force()
        try:
            self.window.deiconify()
            self.window.lift()
        except Exception:
            pass
        self.create_widgets()

    def create_widgets(self):
        header = tk.Frame(self.window, bg='#16a085', height=70)
        header.pack(fill=tk.X)
        tk.Label(header, text=f'AUXILIAR - {self.nombre}', bg='#16a085', fg='white', font=("Arial",14,'bold')).pack(side=tk.LEFT,padx=12)
        info = f"{self.user.get('username','')} — {self.user.get('nombre','')} {self.user.get('apellido','')} — {self.user.get('cedula','')}"
        tk.Label(header, text=info, bg='#16a085', fg='white', font=("Arial",10)).pack(side=tk.RIGHT, padx=12)

        main = tk.Frame(self.window)
        main.pack(fill=tk.BOTH, expand=True)
        menu = tk.Frame(main, bg='#1abc9c', width=220)
        menu.pack(side=tk.LEFT, fill=tk.Y)
        menu.pack_propagate(False)
        buttons = [
            ('Movimientos', self.movimientos),
            ('Inventario y Conteo', self.inventario),
            ('Alertas', self.alertas),
            ('Cerrar Sesión', self.cerrar)
        ]
        for t,c in buttons:
            tk.Button(menu, text=t, bg='#16a085', fg='white', relief=tk.FLAT, command=c).pack(fill=tk.X, pady=6, padx=8)

        self.content = tk.Frame(main, bg='#ecf0f1')
        self.content.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        self.show_home()

    def show_home(self):
        for w in self.content.winfo_children(): w.destroy()
        tk.Label(self.content, text='Panel Auxiliar: acciones rápidas', font=("Arial",16), bg='#ecf0f1').pack(pady=30)

    # Movimientos: Entrada (+), Salida (-), Cambiar ubicación
    def movimientos(self):
        for w in self.content.winfo_children(): w.destroy()
        tk.Label(self.content, text='MOVIMIENTOS', font=("Arial",14,'bold'), bg='#ecf0f1').pack(pady=8)
        tk.Button(self.content, text='Registrar Entrada (+)', command=self.registrar_entrada, bg='#27ae60', fg='white').pack(pady=6)
        tk.Button(self.content, text='Registrar Salida (-)', command=self.registrar_salida, bg='#e74c3c', fg='white').pack(pady=6)
        tk.Button(self.content, text='Cambiar Ubicación', command=self.cambiar_ubicacion, bg='#3498db', fg='white').pack(pady=6)

    def registrar_entrada(self):
        pid = simpledialog.askstring('Entrada', 'ID o código de producto:')
        if not pid: return
        qty = simpledialog.askinteger('Cantidad', 'Cantidad a ingresar:', minvalue=1)
        if qty is None: return
        products = load_products()
        prod = next((p for p in products if (p.get('id')==pid or p.get('codigo')==pid)), None)
        if not prod:
            messagebox.showerror('Error','Producto no encontrado')
            return
        prod['stock'] = prod.get('stock',0) + int(qty)
        save_products(products)
        save_movements(load_movements() + [{
            'id': new_id('m_'), 'user_id': self.user_id, 'username': self.user.get('username'),
            'tipo':'ENTRADA', 'descripcion': f'Entrada {qty} - {prod.get("nombre")}', 'producto_id': prod.get('id'),
            'fecha': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }])
        messagebox.showinfo('Ok','Entrada registrada')

    def registrar_salida(self):
        pid = simpledialog.askstring('Salida', 'ID o código de producto:')
        if not pid: return
        qty = simpledialog.askinteger('Cantidad', 'Cantidad a retirar:', minvalue=1)
        if qty is None: return
        products = load_products()
        prod = next((p for p in products if (p.get('id')==pid or p.get('codigo')==pid)), None)
        if not prod:
            messagebox.showerror('Error','Producto no encontrado')
            return
        if prod.get('stock',0) < qty:
            messagebox.showerror('Error','Stock insuficiente')
            return
        prod['stock'] = prod.get('stock',0) - int(qty)
        save_products(products)
        save_movements(load_movements() + [{
            'id': new_id('m_'), 'user_id': self.user_id, 'username': self.user.get('username'),
            'tipo':'SALIDA', 'descripcion': f'Salida {qty} - {prod.get("nombre")}', 'producto_id': prod.get('id'),
            'fecha': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }])
        messagebox.showinfo('Ok','Salida registrada')

    def cambiar_ubicacion(self):
        pid = simpledialog.askstring('Ubicación', 'ID o código de producto:')
        if not pid: return
        dest = simpledialog.askstring('Destino', 'Pasillo/Estante:')
        if not dest: return
        products = load_products()
        prod = next((p for p in products if (p.get('id')==pid or p.get('codigo')==pid)), None)
        if not prod:
            messagebox.showerror('Error','Producto no encontrado')
            return
        try:
            pas, est = dest.split('/')
            prod['ubicacion'] = {'pasillo':pas.strip(), 'estante':est.strip()}
        except Exception:
            prod['ubicacion'] = {'info': dest}
        save_products(products)
        save_movements(load_movements() + [{
            'id': new_id('m_'), 'user_id': self.user_id, 'username': self.user.get('username'),
            'tipo':'CAMBIO_UBICACION', 'descripcion': f'Cambio ubicación {prod.get("nombre")} -> {dest}', 'producto_id': prod.get('id'),
            'fecha': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }])
        messagebox.showinfo('Ok','Ubicación cambiada')

    # Inventario y Conteo
    def inventario(self):
        for w in self.content.winfo_children(): w.destroy()
        tk.Label(self.content, text='INVENTARIO Y CONTEO', font=("Arial",14,'bold'), bg='#ecf0f1').pack(pady=8)
        tk.Button(self.content, text='Realizar Conteo Físico', command=self.conteo_fisico, bg='#f39c12', fg='white').pack(pady=6)
        tk.Button(self.content, text='Reportar Producto Dañado/Incompleto', command=self.reportar_danado, bg='#e74c3c', fg='white').pack(pady=6)
        tk.Button(self.content, text='Consultar Ubicación de un Producto', command=self.consultar_ubicacion, bg='#3498db', fg='white').pack(pady=6)

    def conteo_fisico(self):
        pid = simpledialog.askstring('Conteo', 'ID o código de producto:')
        if not pid: return
        qty = simpledialog.askinteger('Conteo', 'Cantidad contada:', minvalue=0)
        if qty is None: return
        products = load_products()
        prod = next((p for p in products if (p.get('id')==pid or p.get('codigo')==pid)), None)
        if not prod:
            messagebox.showerror('Error','Producto no encontrado')
            return
        prod['stock'] = int(qty)
        save_products(products)
        save_movements(load_movements() + [{
            'id': new_id('m_'), 'user_id': self.user_id, 'username': self.user.get('username'),
            'tipo':'CONTEO', 'descripcion': f'Conteo físico {qty} - {prod.get("nombre")}', 'producto_id': prod.get('id'),
            'fecha': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }])
        messagebox.showinfo('Ok','Conteo registrado')

    def reportar_danado(self):
        pid = simpledialog.askstring('Reportar', 'ID o código de producto:')
        if not pid: return
        qty = simpledialog.askinteger('Cantidad', 'Cantidad dañada/incompleta:', minvalue=1)
        if qty is None: return
        reason = simpledialog.askstring('Razón', 'Motivo:')
        products = load_products()
        prod = next((p for p in products if (p.get('id')==pid or p.get('codigo')==pid)), None)
        if not prod:
            messagebox.showerror('Error','Producto no encontrado')
            return
        prod['stock'] = max(0, prod.get('stock',0) - int(qty))
        save_products(products)
        save_movements(load_movements() + [{
            'id': new_id('m_'), 'user_id': self.user_id, 'username': self.user.get('username'),
            'tipo':'DANADO', 'descripcion': f'Reportado dañado {qty} - {prod.get("nombre")}. {reason}', 'producto_id': prod.get('id'),
            'fecha': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }])
        messagebox.showinfo('Ok','Producto reportado y stock actualizado')

    def consultar_ubicacion(self):
        pid = simpledialog.askstring('Consultar', 'ID o código de producto:')
        if not pid: return
        products = load_products()
        prod = next((p for p in products if (p.get('id')==pid or p.get('codigo')==pid)), None)
        if not prod:
            messagebox.showerror('Error','Producto no encontrado')
            return
        u = prod.get('ubicacion') or {}
        info = f"Producto: {prod.get('nombre')}\nUbicación: {u.get('pasillo','-')}/{u.get('estante','-')}"
        messagebox.showinfo('Ubicación', info)

    # Alertas
    def alertas(self):
        for w in self.content.winfo_children(): w.destroy()
        tk.Label(self.content, text='ALERTAS', font=("Arial",14,'bold'), bg='#ecf0f1').pack(pady=8)
        tk.Button(self.content, text='Ver productos con stock crítico', command=self.ver_criticos, bg='#e67e22', fg='white').pack(pady=6)

    def ver_criticos(self):
        for w in self.content.winfo_children(): w.destroy()
        tk.Label(self.content, text='PRODUCTOS CON STOCK CRÍTICO', font=("Arial",12,'bold'), bg='#ecf0f1').pack(pady=8)
        tree = ttk.Treeview(self.content, columns=('id','nombre','stock','stock_minimo'), show='headings')
        for h in ('id','nombre','stock','stock_minimo'): tree.heading(h, text=h.upper())
        tree.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        for p in load_products():
            if p.get('stock',0) <= p.get('stock_minimo',5):
                tree.insert('', 'end', values=(p.get('id'), p.get('nombre'), p.get('stock',0), p.get('stock_minimo',5)))

    def cerrar(self):
        if messagebox.askyesno('Salir','Cerrar sesión?'):
            self.window.destroy()
            try: self.login_window.deiconify()
            except Exception: pass
