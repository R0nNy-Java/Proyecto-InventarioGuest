import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime
from core.storage import load_products, save_products, load_movements, save_movements, load_categories, load_users
from .utils import center_window
from core.ids import new_id

class MenuJefe:
    def __init__(self, user, login_window):
        self.user = user
        self.user_id = user['id']
        self.nombre = user.get('nombre', user['username'])
        self.login_window = login_window
        self.window = tk.Toplevel(self.login_window if self.login_window is not None else None)
        self.window.title("Panel Jefe de Bodega")
        center_window(self.window, width=900, height=600)
        try:
            if self.login_window:
                self.login_window.withdraw()
                self.window.transient(self.login_window)
        except Exception:
            pass
        self.window.protocol("WM_DELETE_WINDOW", self.cerrar)
        self.window.focus_force()
        try:
            self.window.deiconify()
            self.window.lift()
        except Exception:
            pass
        self.create_widgets()

    def crear_header(self):
        header = tk.Frame(self.window, bg='#2c3e50', height=70)
        header.pack(fill=tk.X)
        tk.Label(header, text=f"JEFE DE BODEGA - {self.nombre}", bg='#2c3e50', fg='white', font=("Arial",14,"bold")).pack(side=tk.LEFT, padx=12)
        info = f"{self.user.get('username','')} — {self.user.get('nombre','')} {self.user.get('apellido','')} — {self.user.get('cedula','')}"
        tk.Label(header, text=info, bg='#2c3e50', fg='white', font=("Arial",10)).pack(side=tk.RIGHT, padx=12)

    def create_widgets(self):
        self.crear_header()
        main = tk.Frame(self.window)
        main.pack(fill=tk.BOTH, expand=True)
        menu = tk.Frame(main, bg='#34495e', width=240)
        menu.pack(side=tk.LEFT, fill=tk.Y)
        menu.pack_propagate(False)
        self.create_button(menu, "Recepción de Mercancía", self.recepcion)
        self.create_button(menu, "Movimientos y Salidas", self.movimientos)
        self.create_button(menu, "Consultas y Organización", self.consultas)
        self.create_button(menu, "Cerrar Sesión", self.cerrar, bg='#c0392b')

        self.content = tk.Frame(main, bg='#ecf0f1')
        self.content.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        self.show_home()

    def create_button(self, parent, text, cmd, bg='#34495e'):
        tk.Button(parent, text=text, bg=bg, fg='white', relief=tk.FLAT, command=cmd, padx=10, pady=12).pack(fill=tk.X, pady=6, padx=8)

    def show_home(self):
        for w in self.content.winfo_children(): w.destroy()
        tk.Label(self.content, text='Seleccione una opción', font=("Arial",16), bg='#ecf0f1').pack(pady=30)

    # ===== Recepción =====
    def recepcion(self):
        for w in self.content.winfo_children(): w.destroy()
        tk.Label(self.content, text='RECEPCIÓN DE MERCANCÍA', font=("Arial",14,"bold"), bg='#ecf0f1').pack(pady=10)

        # Lista de productos para recibir
        frame = tk.Frame(self.content, bg='#ecf0f1')
        frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=8)

        cols = ('id','nombre','stock')
        tree = ttk.Treeview(frame, columns=cols, show='headings')
        for c in cols: tree.heading(c, text=c.upper())
        tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)

        scrollbar = ttk.Scrollbar(frame, orient='vertical', command=tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.configure(yscrollcommand=scrollbar.set)

        products = load_products()
        for p in products:
            tree.insert('', 'end', values=(p.get('id'), p.get('nombre'), p.get('stock',0)))

        def validar_ingreso():
            sel = tree.selection()
            if not sel: return messagebox.showwarning('Aviso','Seleccione un producto')
            item = tree.item(sel[0])
            pid = item['values'][0]
            prod = next((x for x in products if x.get('id')==pid), None)
            if not prod: return
            # pedir cantidad entregada y orden de compra
            cantidad = simpledialog.askinteger('Validar ingreso', 'Cantidad recibida:', minvalue=0)
            if cantidad is None: return
            oc = simpledialog.askstring('Orden de compra', 'Número de orden de compra (opcional):')
            # opcional: registrar lote y vencimiento
            lote = simpledialog.askstring('Lote', 'Lote (opcional):')
            venc = simpledialog.askstring('Vencimiento', 'Fecha de vencimiento (YYYY-MM-DD) (opcional):')
            # asignar ubicación
            ubic = simpledialog.askstring('Ubicación', 'Pasillo/Estante (ej: A/3):')
            # actualizar producto
            prod['stock'] = prod.get('stock',0) + int(cantidad)
            if lote or venc:
                lotes = prod.setdefault('lotes', [])
                lotes.append({'lote': lote or '', 'vencimiento': venc or '', 'cantidad': int(cantidad)})
            if ubic:
                try:
                    pasillo, estante = ubic.split('/')
                    prod['ubicacion'] = {'pasillo': pasillo.strip(), 'estante': estante.strip()}
                except Exception:
                    prod['ubicacion'] = {'info': ubic}
            save_products(products)
            save_movements(load_movements() + [{
                'id': new_id('m_'), 'user_id': self.user_id, 'username': self.user.get('username'),
                'tipo': 'RECEPCION', 'descripcion': f'Recepción {cantidad} de {prod.get("nombre")}', 'producto_id': pid,
                'fecha': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }])
            messagebox.showinfo('Ok','Ingreso validado y registrado')
            self.recepcion()

        tk.Button(self.content, text='Validar ingreso', command=validar_ingreso, bg='#27ae60', fg='white').pack(pady=8)

    # ===== Movimientos =====
    def movimientos(self):
        for w in self.content.winfo_children(): w.destroy()
        tk.Label(self.content, text='TRANSFERENCIAS ENTRE ESTANTES', font=("Arial",14,"bold"), bg='#ecf0f1').pack(pady=8)
        frame = tk.Frame(self.content, bg='#ecf0f1')
        frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=8)
        products = load_products()

        cols = ('id','nombre','ubicacion')
        tree = ttk.Treeview(frame, columns=cols, show='headings')
        for c in cols: tree.heading(c, text=c.upper())
        tree.pack(fill=tk.BOTH, expand=True)
        for p in products:
            u = p.get('ubicacion') or {}
            ustr = f"{u.get('pasillo','')}/{u.get('estante','')}" if isinstance(u, dict) else str(u)
            tree.insert('', 'end', values=(p.get('id'), p.get('nombre'), ustr))

        def transferir():
            sel = tree.selection()
            if not sel: return messagebox.showwarning('Aviso','Seleccione un producto')
            pid = tree.item(sel[0])['values'][0]
            dest = simpledialog.askstring('Destino', 'Nueva ubicación Pasillo/Estante:')
            if not dest: return
            prod = next((x for x in products if x.get('id')==pid), None)
            if not prod: return
            try:
                pas, est = dest.split('/')
                prod['ubicacion'] = {'pasillo':pas.strip(), 'estante':est.strip()}
            except Exception:
                prod['ubicacion'] = {'info': dest}
            save_products(products)
            save_movements(load_movements() + [{
                'id': new_id('m_'), 'user_id': self.user_id, 'username': self.user.get('username'),
                'tipo': 'TRANSFERENCIA', 'descripcion': f'Transferido {prod.get("nombre")} a {dest}', 'producto_id': pid,
                'fecha': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }])
            messagebox.showinfo('Ok','Transferencia registrada')
            self.movimientos()

        tk.Button(self.content, text='Transferir entre estantes', command=transferir, bg='#3498db', fg='white').pack(pady=8)

    # ===== Consultas =====
    def consultas(self):
        for w in self.content.winfo_children(): w.destroy()
        tk.Label(self.content, text='CONSULTAS Y ORGANIZACIÓN', font=("Arial",14,"bold"), bg='#ecf0f1').pack(pady=8)
        tk.Button(self.content, text='Ver productos por ubicación', command=self.ver_por_ubicacion, bg='#2980b9', fg='white').pack(pady=6)
        tk.Button(self.content, text='Reporte de próximos a vencer', command=self.reporte_vencimientos, bg='#e67e22', fg='white').pack(pady=6)

    def ver_por_ubicacion(self):
        for w in self.content.winfo_children(): w.destroy()
        tk.Label(self.content, text='PRODUCTOS POR UBICACIÓN', font=("Arial",12,"bold"), bg='#ecf0f1').pack(pady=8)
        frame = tk.Frame(self.content, bg='#ecf0f1')
        frame.pack(fill=tk.BOTH, expand=True, padx=8)
        tree = ttk.Treeview(frame, columns=('id','nombre','pasillo','estante'), show='headings')
        for h in ('id','nombre','pasillo','estante'): tree.heading(h, text=h.upper())
        tree.pack(fill=tk.BOTH, expand=True)
        for p in load_products():
            u = p.get('ubicacion') or {}
            tree.insert('', 'end', values=(p.get('id'), p.get('nombre'), u.get('pasillo','-'), u.get('estante','-')))

    def reporte_vencimientos(self):
        for w in self.content.winfo_children(): w.destroy()
        tk.Label(self.content, text='PRODUCTOS PRÓXIMOS A VENCER', font=("Arial",12,"bold"), bg='#ecf0f1').pack(pady=8)
        tree = ttk.Treeview(self.content, columns=('producto','lote','vencimiento','cantidad'), show='headings')
        for h in ('producto','lote','vencimiento','cantidad'): tree.heading(h, text=h.upper())
        tree.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        from datetime import datetime, timedelta
        hoy = datetime.now()
        proximos = hoy + timedelta(days=30)
        for p in load_products():
            lotes = p.get('lotes', [])
            for L in lotes:
                v = L.get('vencimiento')
                try:
                    dv = datetime.strptime(v, '%Y-%m-%d')
                    if dv <= proximos:
                        tree.insert('', 'end', values=(p.get('nombre'), L.get('lote'), v, L.get('cantidad')))
                except Exception:
                    continue

    def cerrar(self):
        if messagebox.askyesno('Salir','Cerrar sesión?'):
            self.window.destroy()
            try: self.login_window.deiconify()
            except Exception: pass
