import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime
import shutil
import os
from core.storage import (load_users, save_users, load_categories, save_categories,
                          load_products, save_products, load_movements, save_movements,
                          _hash_password)
from .utils import center_window, center_modal
from core.ids import new_id
from core.reporting import generate_stock_report
from core.settings import load_settings, save_settings, BASE_DIR, DATA_DIR

class MenuAdmin:
    def __init__(self, user, login_window):
        self.user = user
        self.user_id = user['id']
        self.username = user['username']
        self.nombre = user.get('nombre', user['username'])
        self.login_window = login_window
        
        self.window = tk.Toplevel(self.login_window if self.login_window is not None else None)
        self.window.title("Panel de Administrador")
        center_window(self.window, width=900, height=600)
        try:
            if self.login_window:
                self.login_window.withdraw()
                self.window.transient(self.login_window)
        except Exception:
            pass
        self.window.protocol("WM_DELETE_WINDOW", self.cerrar_sesion)
        self.window.focus_force()
        try:
            self.window.deiconify()
            self.window.lift()
        except Exception:
            pass
        self.create_widgets()
    
    
    
    def rebuild_ui(self):
        # Destruir todo lo que ya existe en la ventana para evitar duplicados
        for widget in self.window.winfo_children():
            try:
                widget.destroy()
            except Exception:
                pass

    def create_widgets(self):
        """Crear interfaz"""
        # Header
        header = tk.Frame(self.window, bg='#34495e', height=80)
        header.pack(fill=tk.X)
        
        title = tk.Label(
            header,
            text="PANEL DE ADMINISTRADOR",
            font=("Arial", 20, "bold"),
            bg='#34495e',
            fg='white'
        )
        title.pack(side=tk.LEFT, padx=20, pady=20)
        
        user_info = tk.Label(
            header,
            text=f"Usuario: {self.nombre}",
            font=("Arial", 11),
            bg='#34495e',
            fg='white'
        )
        user_info.pack(side=tk.RIGHT, padx=20)
        
        # Frame principal con menú lateral y contenido
        main_container = tk.Frame(self.window)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Menú lateral
        menu_frame = tk.Frame(main_container, bg='#2c3e50', width=250)
        menu_frame.pack(side=tk.LEFT, fill=tk.Y)
        menu_frame.pack_propagate(False)
        
        # Botones del menú
        self.create_menu_button(menu_frame, "👥 Gestión de Personal", self.gestion_personal)
        self.create_menu_button(menu_frame, "📦 Control de Inventario", self.control_inventario)
        self.create_menu_button(menu_frame, "📊 Reportes y Sistema", self.reportes_sistema)
        
        tk.Frame(menu_frame, bg='#2c3e50', height=20).pack()
        
        self.create_menu_button(menu_frame, "⚙️ Actualizar Mis Datos", self.actualizar_datos, bg='#16a085')
        self.create_menu_button(menu_frame, "🚪 Cerrar Sesión", self.cerrar_sesion, bg='#c0392b')
        # Agregar botón de reporte de stock para admin
        self.create_menu_button(menu_frame, "📄 Generar reporte de stock (PDF)", self.generate_stock_pdf, bg='#d35400')
        
        # Área de contenido
        self.content_frame = tk.Frame(main_container, bg='#ecf0f1')
        self.content_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Mostrar página de inicio
        self.show_home()
    
    def create_menu_button(self, parent, text, command, bg='#34495e'):
        """Crear botón de menú"""
        btn = tk.Button(
            parent,
            text=text,
            font=("Arial", 11),
            bg=bg,
            fg='white',
            relief=tk.FLAT,
            cursor="hand2",
            command=command,
            anchor='w',
            padx=20,
            pady=15
        )
        btn.pack(fill=tk.X, pady=2)
        
        # Hover effect
        btn.bind("<Enter>", lambda e: btn.config(bg=self.lighten_color(bg)))
        btn.bind("<Leave>", lambda e: btn.config(bg=bg))
    
    def lighten_color(self, color):
        """Aclarar color para hover"""
        colors = {
            '#34495e': '#3d566e',
            '#16a085': '#1abc9c',
            '#c0392b': '#e74c3c'
        }
        return colors.get(color, color)
    
    def clear_content(self):
        """Limpiar área de contenido"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
    
    def show_home(self):
        """Mostrar página de inicio"""
        self.clear_content()
        
        welcome = tk.Label(
            self.content_frame,
            text=f"Bienvenido, {self.nombre}",
            font=("Arial", 24, "bold"),
            bg='#ecf0f1',
            fg='#2c3e50'
        )
        welcome.pack(pady=50)
        
        info = tk.Label(
            self.content_frame,
            text="Seleccione una opción del menú lateral",
            font=("Arial", 14),
            bg='#ecf0f1',
            fg='#7f8c8d'
        )
        info.pack()

    # Nota: la generación de reportes en texto fue eliminada; use la opción PDF.
    
    def registrar_movimiento(self, tipo, descripcion, producto_id=None):
        """Registrar movimiento en el historial"""
        movements = load_movements()
        movements.append({
            'id': new_id('m_'),
            'user_id': self.user_id,
            'username': self.username,
            'tipo': tipo,
            'descripcion': descripcion,
            'producto_id': producto_id,
            'fecha': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })
        save_movements(movements)

    def generate_stock_pdf(self):
        try:
            path = generate_stock_report()
            messagebox.showinfo('Reporte generado', f'Reporte guardado en: {path}')
        except Exception as e:
            messagebox.showerror('Error', f'No fue posible generar el reporte: {e}')
    
    # ===== GESTIÓN DE PERSONAL =====
    def gestion_personal(self):
        """Mostrar opciones de gestión de personal"""
        self.clear_content()
        
        title = tk.Label(
            self.content_frame,
            text="GESTIÓN DE PERSONAL",
            font=("Arial", 18, "bold"),
            bg='#ecf0f1',
            fg='#2c3e50'
        )
        title.pack(pady=20)
        
        # Botones de opciones
        btn_frame = tk.Frame(self.content_frame, bg='#ecf0f1')
        btn_frame.pack(pady=20)
        
        tk.Button(
            btn_frame,
            text="Listar Usuarios y Cambiar Roles",
            font=("Arial", 12),
            bg='#3498db',
            fg='white',
            width=30,
            height=2,
            relief=tk.FLAT,
            cursor="hand2",
            command=self.listar_usuarios
        ).pack(pady=10)
        
        tk.Button(
            btn_frame,
            text="Eliminar/Suspender Cuenta",
            font=("Arial", 12),
            bg='#e74c3c',
            fg='white',
            width=30,
            height=2,
            relief=tk.FLAT,
            cursor="hand2",
            command=self.suspender_usuario
        ).pack(pady=10)
        
        tk.Button(
            btn_frame,
            text="Crear Nuevo Usuario",
            font=("Arial", 12),
            bg='#27ae60',
            fg='white',
            width=30,
            height=2,
            relief=tk.FLAT,
            cursor="hand2",
            command=self.crear_usuario
        ).pack(pady=10)


        tk.Button(
            btn_frame,
            text="Editar Datos de Usuario",
            font=("Arial", 12),
            bg='#9b59b6',
            fg='white',
            width=30,
            height=2,
            relief=tk.FLAT,
            cursor="hand2",
            command=self.editar_usuario
        ).pack(pady=10)
    
    def listar_usuarios(self):
        """Listar usuarios y permitir cambiar roles"""
        self.clear_content()
        
        title = tk.Label(
            self.content_frame,
            text="LISTA DE USUARIOS",
            font=("Arial", 16, "bold"),
            bg='#ecf0f1',
            fg='#2c3e50'
        )
        title.pack(pady=10)
        
        # Frame para tabla
        tree_frame = tk.Frame(self.content_frame, bg='#ecf0f1')
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Scrollbar
        scrollbar = tk.Scrollbar(tree_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Treeview
        columns = ('ID', 'Usuario', 'Email', 'Rol', 'Estado')
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', yscrollcommand=scrollbar.set)
        
        for col in columns:
            tree.heading(col, text=col)
            if col == 'Email':
                tree.column(col, width=200)
        
        scrollbar.config(command=tree.yview)
        tree.pack(fill=tk.BOTH, expand=True)
        
        # Cargar usuarios
        users = load_users()
        for user in users:
            estado = user.get('estado', 'ACTIVO')
            if user.get('locked_until', 0) > datetime.now().timestamp():
                estado = 'BLOQUEADO'
            tree.insert('', tk.END, values=(
                user['id'],
                user['username'],
                user.get('email', ''),
                user.get('role', 'AUXILIAR'),
                estado
            ))
        
        # Función para cambiar rol
        def cambiar_rol():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("Aviso", "Seleccione un usuario")
                return
            
            item = tree.item(selection[0])
            user_id = item['values'][0]
            username = item['values'][1]
            
            # No permitir cambiar rol de root
            if username == 'root':
                messagebox.showerror("Error", "No se puede modificar el usuario root")
                return
            
            # Mostrar diálogo con combobox para elegir rol
            dialog = tk.Toplevel(self.window)
            dialog.title("Cambiar Rol")
            center_modal(dialog)

            tk.Label(dialog, text=f"Usuario: {username}", font=("Arial", 12)).pack(pady=8)

            current_role = item['values'][3] if len(item['values']) > 3 else 'AUXILIAR'
            rol_var = tk.StringVar(value=current_role)
            rol_combo = ttk.Combobox(dialog, textvariable=rol_var, state='readonly', width=30)
            rol_combo['values'] = ['AUXILIAR', 'JEFE_BODEGA', 'ADMIN']
            rol_combo.pack(pady=6)

            def aplicar():
                nuevo_rol = rol_var.get()
                if not nuevo_rol:
                    messagebox.showerror("Error", "Seleccione un rol")
                    return
                users = load_users()
                user = next((u for u in users if u['id'] == user_id), None)
                if user:
                    user['role'] = nuevo_rol
                    save_users(users)
                    self.registrar_movimiento('CAMBIAR_ROL', f'Cambió rol de {username} a {nuevo_rol}')
                    messagebox.showinfo("Éxito", f"Rol actualizado a {nuevo_rol}")
                    dialog.destroy()
                    self.listar_usuarios()

            btns = tk.Frame(dialog)
            btns.pack(pady=10)
            tk.Button(btns, text="Aplicar", bg='#27ae60', fg='white', width=12, command=aplicar).pack(side=tk.LEFT, padx=6)
            tk.Button(btns, text="Cancelar", bg='#95a5a6', fg='white', width=12, command=dialog.destroy).pack(side=tk.LEFT, padx=6)
        
        # Botones
        btn_frame = tk.Frame(self.content_frame, bg='#ecf0f1')
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="Cambiar Rol", bg='#3498db', fg='white', command=cambiar_rol).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Volver", bg='#95a5a6', fg='white', command=self.gestion_personal).pack(side=tk.LEFT, padx=5)
    
    def suspender_usuario(self):
        """Suspender o eliminar usuario"""
        self.clear_content()
        
        title = tk.Label(
            self.content_frame,
            text="SUSPENDER/ELIMINAR USUARIO",
            font=("Arial", 16, "bold"),
            bg='#ecf0f1',
            fg='#2c3e50'
        )
        title.pack(pady=10)
        
        # Frame para tabla
        tree_frame = tk.Frame(self.content_frame, bg='#ecf0f1')
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        scrollbar = tk.Scrollbar(tree_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        columns = ('ID', 'Usuario', 'Email', 'Rol', 'Estado')
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', yscrollcommand=scrollbar.set)
        
        for col in columns:
            tree.heading(col, text=col)
        
        scrollbar.config(command=tree.yview)
        tree.pack(fill=tk.BOTH, expand=True)
        
        # Cargar usuarios
        def cargar_usuarios():
            tree.delete(*tree.get_children())
            users = load_users()
            for user in users:
                estado = 'ACTIVO' if user.get('locked_until', 0) <= datetime.now().timestamp() else 'BLOQUEADO'
                tree.insert('', tk.END, values=(
                    user['id'],
                    user['username'],
                    user.get('email', ''),
                    user.get('role', 'AUXILIAR'),
                    estado
                ))
        
        cargar_usuarios()
        
        # Función para suspender
        def suspender():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("Aviso", "Seleccione un usuario")
                return
            
            item = tree.item(selection[0])
            user_id = item['values'][0]
            username = item['values'][1]
            
            if username == 'root':
                messagebox.showerror("Error", "No se puede suspender el usuario root")
                return
            
            if messagebox.askyesno("Confirmar", f"¿Suspender usuario {username}?"):
                users = load_users()
                user = next((u for u in users if u['id'] == user_id), None)
                if user:
                    # Bloquear por 1 año
                    user['locked_until'] = int((datetime.now().timestamp() + 31536000))
                    save_users(users)
                    self.registrar_movimiento('SUSPENDER_USUARIO', f'Suspendió al usuario {username}')
                    messagebox.showinfo("Éxito", "Usuario suspendido")
                    cargar_usuarios()
        
        # Función para eliminar
        def eliminar():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("Aviso", "Seleccione un usuario")
                return
            
            item = tree.item(selection[0])
            user_id = item['values'][0]
            username = item['values'][1]
            
            if username == 'root':
                messagebox.showerror("Error", "No se puede eliminar el usuario root")
                return
            
            if messagebox.askyesno("Confirmar", f"¿ELIMINAR permanentemente al usuario {username}?\nEsta acción no se puede deshacer."):
                users = load_users()
                users = [u for u in users if u['id'] != user_id]
                save_users(users)
                self.registrar_movimiento('ELIMINAR_USUARIO', f'Eliminó al usuario {username}')
                messagebox.showinfo("Éxito", "Usuario eliminado")
                cargar_usuarios()
        
        # Botones
        btn_frame = tk.Frame(self.content_frame, bg='#ecf0f1')
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="Suspender", bg='#e67e22', fg='white', command=suspender).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Eliminar", bg='#e74c3c', fg='white', command=eliminar).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Volver", bg='#95a5a6', fg='white', command=self.gestion_personal).pack(side=tk.LEFT, padx=5)
    
    def crear_usuario(self):
        """Crear nuevo usuario"""
        dialog = tk.Toplevel(self.window)
        dialog.title("Crear Usuario")
        center_modal(dialog)
        
        tk.Label(dialog, text="CREAR NUEVO USUARIO", font=("Arial", 14, "bold")).pack(pady=20)

        frame = tk.Frame(dialog)
        frame.pack(pady=10)

        tk.Label(frame, text="Nombre:").grid(row=0, column=0, sticky='w', pady=5)
        nombre_entry = tk.Entry(frame, width=25)
        nombre_entry.grid(row=0, column=1, pady=5)

        tk.Label(frame, text="Apellido:").grid(row=1, column=0, sticky='w', pady=5)
        apellido_entry = tk.Entry(frame, width=25)
        apellido_entry.grid(row=1, column=1, pady=5)

        tk.Label(frame, text="Teléfono:").grid(row=2, column=0, sticky='w', pady=5)
        telefono_entry = tk.Entry(frame, width=25)
        telefono_entry.grid(row=2, column=1, pady=5)

        tk.Label(frame, text="Usuario:").grid(row=3, column=0, sticky='w', pady=5)
        username_entry = tk.Entry(frame, width=25)
        username_entry.grid(row=3, column=1, pady=5)

        tk.Label(frame, text="Email:").grid(row=4, column=0, sticky='w', pady=5)
        email_entry = tk.Entry(frame, width=25)
        email_entry.grid(row=4, column=1, pady=5)

        tk.Label(frame, text="Cédula:").grid(row=5, column=0, sticky='w', pady=5)
        cedula_entry = tk.Entry(frame, width=25)
        cedula_entry.grid(row=5, column=1, pady=5)

        tk.Label(frame, text="Contraseña:").grid(row=6, column=0, sticky='w', pady=5)
        password_entry = tk.Entry(frame, width=25, show='*')
        password_entry.grid(row=6, column=1, pady=5)

        tk.Label(frame, text="Rol:").grid(row=7, column=0, sticky='w', pady=5)
        rol_var = tk.StringVar(value='AUXILIAR')
        rol_combo = ttk.Combobox(frame, textvariable=rol_var, width=22, state='readonly')
        rol_combo['values'] = ['AUXILIAR', 'JEFE_BODEGA', 'ADMIN']
        rol_combo.grid(row=7, column=1, pady=5)
        
        def crear():
            nombre = nombre_entry.get().strip()
            apellido = apellido_entry.get().strip()
            telefono = telefono_entry.get().strip()
            username = username_entry.get().strip()
            email = email_entry.get().strip()
            cedula = cedula_entry.get().strip()
            password = password_entry.get().strip()
            rol = rol_var.get()
            
            if not username or not password:
                messagebox.showerror("Error", "Usuario y contraseña son obligatorios")
                return
            
            if len(password) < 6:
                messagebox.showerror("Error", "La contraseña debe tener al menos 6 caracteres")
                return
            
            users = load_users()
            if any(u['username'] == username for u in users):
                messagebox.showerror("Error", "El usuario ya existe")
                return
            
            salt, password_hash = _hash_password(password)
            new_user = {
                'id': new_id('u_'),
                'username': username,
                'nombre': nombre if nombre else username,
                'apellido': apellido,
                'telefono': telefono,
                'email': email,
                'cedula': cedula,
                'role': rol,
                'salt': salt,
                'password': password_hash,
                'failed_attempts': 0,
                'locked_until': 0,
                'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            users.append(new_user)
            save_users(users)
            self.registrar_movimiento('CREAR_USUARIO', f'Creó usuario {username} con rol {rol}')
            messagebox.showinfo("Éxito", "Usuario creado correctamente")
            dialog.destroy()
        
        tk.Button(dialog, text="Crear", bg='#27ae60', fg='white', width=15, command=crear).pack(pady=20)
    
    # ===== CONTROL DE INVENTARIO =====
    def editar_usuario(self):
        """Editar datos de cualquier usuario (solo admin)"""
        # Pedir username a editar
        target = simpledialog.askstring("Editar Usuario", "Ingrese el username del usuario a editar:")
        if not target:
            return

        users = load_users()
        user_data = next((u for u in users if u.get("username", "").lower() == target.strip().lower()), None)

        if not user_data:
            messagebox.showerror("No encontrado", f"No existe un usuario con username: {target}")
            return

        dialog = tk.Toplevel(self.window)
        dialog.title(f"Editar Usuario: {user_data.get('username')}")
        center_modal(dialog)

        tk.Label(dialog, text="EDITAR DATOS DE USUARIO", font=("Arial", 14, "bold")).pack(pady=15)

        form = tk.Frame(dialog)
        form.pack(fill=tk.BOTH, expand=True, padx=20)

        def row(label, default="", show=None):
            tk.Label(form, text=label, font=("Arial", 11)).pack(anchor="w", pady=(10, 2))
            e = tk.Entry(form, font=("Arial", 11), show=show) if show else tk.Entry(form, font=("Arial", 11))
            e.pack(fill=tk.X)
            e.insert(0, default if default is not None else "")
            return e

        ent_nombre = row("Nombre:", user_data.get("nombre", ""))
        ent_username = row("Username:", user_data.get("username", ""))
        ent_email = row("Email:", user_data.get("email", ""))
        ent_cedula = row("Cédula:", user_data.get("cedula", ""))
        ent_password = row("Nueva contraseña (opcional):", "", show="*")

        hint = tk.Label(dialog, text="* Si dejas la contraseña vacía, no se cambia.", font=("Arial", 9))
        hint.pack(pady=(8, 0))

        def guardar():
            nuevo_nombre = ent_nombre.get().strip()
            nuevo_username = ent_username.get().strip()
            nuevo_email = ent_email.get().strip()
            nueva_cedula = ent_cedula.get().strip()
            nueva_pass = ent_password.get().strip()

            if not nuevo_username:
                messagebox.showerror("Error", "El username no puede estar vacío.")
                return

            # Validar que el username no esté en uso por otro usuario
            for u in users:
                if u.get("id") != user_data.get("id") and u.get("username", "").lower() == nuevo_username.lower():
                    messagebox.showerror("Error", "Ese username ya está en uso por otro usuario.")
                    return

            user_data["nombre"] = nuevo_nombre
            user_data["username"] = nuevo_username
            user_data["email"] = nuevo_email
            user_data["cedula"] = nueva_cedula

            if nueva_pass:
                if len(nueva_pass) < 6:
                    messagebox.showerror("Error", "La contraseña debe tener al menos 6 caracteres.")
                    return
                salt, hashed = _hash_password(nueva_pass)
                user_data["salt"] = salt
                user_data["password"] = hashed

            save_users(users)
            messagebox.showinfo("Listo", "Usuario actualizado correctamente.")
            dialog.destroy()

        btns = tk.Frame(dialog)
        btns.pack(pady=15)

        tk.Button(btns, text="Guardar", width=14, bg="#27ae60", fg="white", command=guardar).pack(side=tk.LEFT, padx=10)
        tk.Button(btns, text="Cancelar", width=14, bg="#95a5a6", fg="white", command=dialog.destroy).pack(side=tk.LEFT, padx=10)

    def control_inventario(self):
        """Mostrar opciones de control de inventario"""
        self.clear_content()
        
        title = tk.Label(
            self.content_frame,
            text="CONTROL DE INVENTARIO",
            font=("Arial", 18, "bold"),
            bg='#ecf0f1',
            fg='#2c3e50'
        )
        title.pack(pady=20)
        
        btn_frame = tk.Frame(self.content_frame, bg='#ecf0f1')
        btn_frame.pack(pady=20)
        
        tk.Button(
            btn_frame,
            text="Gestión de Productos",
            font=("Arial", 12),
            bg='#3498db',
            fg='white',
            width=30,
            height=2,
            relief=tk.FLAT,
            cursor="hand2",
            command=self.gestion_productos
        ).pack(pady=10)
        
        tk.Button(
            btn_frame,
            text="Gestión de Categorías",
            font=("Arial", 12),
            bg='#9b59b6',
            fg='white',
            width=30,
            height=2,
            relief=tk.FLAT,
            cursor="hand2",
            command=self.gestion_categorias
        ).pack(pady=10)

        tk.Button(
            btn_frame,
            text="Configurar alertas de stock mínimo",
            font=("Arial", 12),
            bg='#f39c12',
            fg='white',
            width=30,
            height=2,
            relief=tk.FLAT,
            cursor="hand2",
            command=self.configurar_alertas
        ).pack(pady=10)
    
    def gestion_productos(self):
        """Gestión de productos"""
        self.clear_content()
        
        title = tk.Label(
            self.content_frame,
            text="GESTIÓN DE PRODUCTOS",
            font=("Arial", 16, "bold"),
            bg='#ecf0f1',
            fg='#2c3e50'
        )
        title.pack(pady=10)
        
        # Frame para tabla
        tree_frame = tk.Frame(self.content_frame, bg='#ecf0f1')
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        scrollbar = tk.Scrollbar(tree_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        columns = ('ID', 'Nombre', 'Categoría', 'Stock', 'Stock Mín', 'Precio')
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', yscrollcommand=scrollbar.set)
        
        for col in columns:
            tree.heading(col, text=col)
            if col == 'Nombre':
                tree.column(col, width=200)
        
        scrollbar.config(command=tree.yview)
        tree.pack(fill=tk.BOTH, expand=True)
        
        def cargar_productos():
            tree.delete(*tree.get_children())
            products = load_products()
            categories = load_categories()
            
            for product in products:
                cat_id = product.get('categoria_id')
                cat_nombre = 'Sin categoría'
                if cat_id:
                    cat = next((c for c in categories if c['id'] == cat_id), None)
                    if cat:
                        cat_nombre = cat['nombre']
                
                tree.insert('', tk.END, values=(
                    product['id'],
                    product['nombre'],
                    cat_nombre,
                    product.get('stock', 0),
                    product.get('stock_minimo', 5),
                    f"${product.get('precio', 0):.2f}"
                ))
        
        cargar_productos()
        
        def ajustar_stock():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("Aviso", "Seleccione un producto")
                return

            item = tree.item(selection[0])
            product_id = item['values'][0]
            product_name = item['values'][1]

            products = load_products()
            product = next((p for p in products if p['id'] == product_id), None)
            if not product:
                return

            try:
                nuevo_stock = simpledialog.askinteger("Ajuste de Stock", f"Producto: {product_name}\nStock actual: {product.get('stock',0)}\nIngrese nuevo stock:", minvalue=0)
            except Exception:
                nuevo_stock = None

            if nuevo_stock is None:
                return

            razon = simpledialog.askstring("Razón", "Ingrese la razón del ajuste (obligatorio):")
            if not razon:
                messagebox.showerror("Error", "La razón es obligatoria")
                return

            antiguo = product.get('stock', 0)
            product['stock'] = int(nuevo_stock)
            save_products(products)
            self.registrar_movimiento('AJUSTE_STOCK', f'Ajuste de stock de {product_name}: {antiguo} -> {nuevo_stock}. Razón: {razon}', product_id)
            messagebox.showinfo('Éxito', f'Stock actualizado: {antiguo} -> {nuevo_stock}')
            cargar_productos()
        
        def crear_producto():
            dialog = tk.Toplevel(self.window)
            dialog.title("Crear Producto")
            center_modal(dialog)
            
            tk.Label(dialog, text="CREAR PRODUCTO", font=("Arial", 14, "bold")).pack(pady=20)
            
            frame = tk.Frame(dialog)
            frame.pack(pady=10)
            
            tk.Label(frame, text="Nombre:").grid(row=0, column=0, sticky='w', pady=5)
            nombre_entry = tk.Entry(frame, width=25)
            nombre_entry.grid(row=0, column=1, pady=5)
            
            tk.Label(frame, text="Categoría:").grid(row=1, column=0, sticky='w', pady=5)
            categories = load_categories()
            cat_var = tk.StringVar()
            cat_combo = ttk.Combobox(frame, textvariable=cat_var, width=22, state='readonly')
            cat_combo['values'] = ['Sin categoría'] + [c['nombre'] for c in categories]
            cat_combo.current(0)
            cat_combo.grid(row=1, column=1, pady=5)
            
            tk.Label(frame, text="Stock Inicial:").grid(row=2, column=0, sticky='w', pady=5)
            stock_entry = tk.Entry(frame, width=25)
            stock_entry.insert(0, '0')
            stock_entry.grid(row=2, column=1, pady=5)
            
            tk.Label(frame, text="Stock Mínimo:").grid(row=3, column=0, sticky='w', pady=5)
            stock_min_entry = tk.Entry(frame, width=25)
            stock_min_entry.insert(0, '5')
            stock_min_entry.grid(row=3, column=1, pady=5)
            
            tk.Label(frame, text="Precio:").grid(row=4, column=0, sticky='w', pady=5)
            precio_entry = tk.Entry(frame, width=25)
            precio_entry.insert(0, '0.00')
            precio_entry.grid(row=4, column=1, pady=5)
            
            def guardar():
                nombre = nombre_entry.get().strip()
                if not nombre:
                    messagebox.showerror("Error", "El nombre es obligatorio")
                    return
                
                try:
                    stock = int(stock_entry.get())
                    stock_min = int(stock_min_entry.get())
                    precio = float(precio_entry.get())
                except ValueError:
                    messagebox.showerror("Error", "Stock y precio deben ser números válidos")
                    return
                
                cat_nombre = cat_var.get()
                cat_id = None
                if cat_nombre != 'Sin categoría':
                    cat = next((c for c in categories if c['nombre'] == cat_nombre), None)
                    if cat:
                        cat_id = cat['id']
                
                products = load_products()
                new_product = {
                    'id': new_id('prod_'),
                    'nombre': nombre,
                    'categoria_id': cat_id,
                    'stock': stock,
                    'stock_minimo': stock_min,
                    'precio': precio,
                    'fecha_creacion': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                }
                
                products.append(new_product)
                save_products(products)
                self.registrar_movimiento('CREAR_PRODUCTO', f'Creó producto {nombre}', new_product['id'])
                messagebox.showinfo("Éxito", "Producto creado correctamente")
                dialog.destroy()
                cargar_productos()
            
            tk.Button(dialog, text="Guardar", bg='#27ae60', fg='white', width=15, command=guardar).pack(pady=20)
        
        def editar_producto():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("Aviso", "Seleccione un producto")
                return
            
            item = tree.item(selection[0])
            product_id = item['values'][0]
            
            products = load_products()
            product = next((p for p in products if p['id'] == product_id), None)
            if not product:
                return
            
            dialog = tk.Toplevel(self.window)
            dialog.title("Editar Producto")
            center_modal(dialog)
            
            tk.Label(dialog, text="EDITAR PRODUCTO", font=("Arial", 14, "bold")).pack(pady=20)
            
            frame = tk.Frame(dialog)
            frame.pack(pady=10)
            
            tk.Label(frame, text="Nombre:").grid(row=0, column=0, sticky='w', pady=5)
            nombre_entry = tk.Entry(frame, width=25)
            nombre_entry.insert(0, product['nombre'])
            nombre_entry.grid(row=0, column=1, pady=5)
            
            tk.Label(frame, text="Categoría:").grid(row=1, column=0, sticky='w', pady=5)
            categories = load_categories()
            cat_var = tk.StringVar()
            cat_combo = ttk.Combobox(frame, textvariable=cat_var, width=22, state='readonly')
            cat_nombres = ['Sin categoría'] + [c['nombre'] for c in categories]
            cat_combo['values'] = cat_nombres
            
            # Seleccionar categoría actual
            if product.get('categoria_id'):
                cat = next((c for c in categories if c['id'] == product['categoria_id']), None)
                if cat:
                    cat_combo.current(cat_nombres.index(cat['nombre']))
                else:
                    cat_combo.current(0)
            else:
                cat_combo.current(0)
            cat_combo.grid(row=1, column=1, pady=5)
            
            tk.Label(frame, text="Stock:").grid(row=2, column=0, sticky='w', pady=5)
            stock_entry = tk.Entry(frame, width=25)
            stock_entry.insert(0, str(product.get('stock', 0)))
            stock_entry.grid(row=2, column=1, pady=5)
            
            tk.Label(frame, text="Stock Mínimo:").grid(row=3, column=0, sticky='w', pady=5)
            stock_min_entry = tk.Entry(frame, width=25)
            stock_min_entry.insert(0, str(product.get('stock_minimo', 5)))
            stock_min_entry.grid(row=3, column=1, pady=5)
            
            tk.Label(frame, text="Precio:").grid(row=4, column=0, sticky='w', pady=5)
            precio_entry = tk.Entry(frame, width=25)
            precio_entry.insert(0, str(product.get('precio', 0)))
            precio_entry.grid(row=4, column=1, pady=5)
            
            def guardar():
                nombre = nombre_entry.get().strip()
                if not nombre:
                    messagebox.showerror("Error", "El nombre es obligatorio")
                    return
                
                try:
                    stock = int(stock_entry.get())
                    stock_min = int(stock_min_entry.get())
                    precio = float(precio_entry.get())
                except ValueError:
                    messagebox.showerror("Error", "Stock y precio deben ser números válidos")
                    return
                
                cat_nombre = cat_var.get()
                cat_id = None
                if cat_nombre != 'Sin categoría':
                    cat = next((c for c in categories if c['nombre'] == cat_nombre), None)
                    if cat:
                        cat_id = cat['id']
                
                product['nombre'] = nombre
                product['categoria_id'] = cat_id
                product['stock'] = stock
                product['stock_minimo'] = stock_min
                product['precio'] = precio
                
                save_products(products)
                self.registrar_movimiento('EDITAR_PRODUCTO', f'Editó producto {nombre}', product_id)
                messagebox.showinfo("Éxito", "Producto actualizado")
                dialog.destroy()
                cargar_productos()
            
            tk.Button(dialog, text="Guardar", bg='#27ae60', fg='white', width=15, command=guardar).pack(pady=20)
        
        def eliminar_producto():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("Aviso", "Seleccione un producto")
                return
            
            item = tree.item(selection[0])
            product_id = item['values'][0]
            product_name = item['values'][1]
            
            if messagebox.askyesno("Confirmar", f"¿Eliminar producto {product_name}?"):
                products = load_products()
                products = [p for p in products if p['id'] != product_id]
                save_products(products)
                self.registrar_movimiento('ELIMINAR_PRODUCTO', f'Eliminó producto {product_name}')
                messagebox.showinfo("Éxito", "Producto eliminado")
                cargar_productos()
        
        # Botones
        btn_frame = tk.Frame(self.content_frame, bg='#ecf0f1')
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="Crear", bg='#27ae60', fg='white', command=crear_producto).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Ajuste Stock", bg='#f39c12', fg='white', command=ajustar_stock).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Editar", bg='#3498db', fg='white', command=editar_producto).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Eliminar", bg='#e74c3c', fg='white', command=eliminar_producto).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Volver", bg='#95a5a6', fg='white', command=self.control_inventario).pack(side=tk.LEFT, padx=5)
    
    def gestion_categorias(self):
        """Gestión de categorías"""
        self.clear_content()
        
        title = tk.Label(
            self.content_frame,
            text="GESTIÓN DE CATEGORÍAS",
            font=("Arial", 16, "bold"),
            bg='#ecf0f1',
            fg='#2c3e50'
        )
        title.pack(pady=10)
        
        tree_frame = tk.Frame(self.content_frame, bg='#ecf0f1')
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        scrollbar = tk.Scrollbar(tree_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        columns = ('ID', 'Nombre', 'Descripción', 'Fecha Creación')
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', yscrollcommand=scrollbar.set)
        
        for col in columns:
            tree.heading(col, text=col)
            if col == 'Descripción':
                tree.column(col, width=300)
        
        scrollbar.config(command=tree.yview)
        tree.pack(fill=tk.BOTH, expand=True)
        
        def cargar_categorias():
            tree.delete(*tree.get_children())
            categories = load_categories()
            for cat in categories:
                tree.insert('', tk.END, values=(
                    cat['id'],
                    cat['nombre'],
                    cat.get('descripcion', ''),
                    cat.get('fecha_creacion', '')
                ))
        
        cargar_categorias()
        
        def crear_categoria():
            dialog = tk.Toplevel(self.window)
            dialog.title("Crear Categoría")
            center_modal(dialog)
            
            tk.Label(dialog, text="CREAR CATEGORÍA", font=("Arial", 14, "bold")).pack(pady=20)
            
            frame = tk.Frame(dialog)
            frame.pack(pady=10)
            
            tk.Label(frame, text="Nombre:").grid(row=0, column=0, sticky='w', pady=5)
            nombre_entry = tk.Entry(frame, width=25)
            nombre_entry.grid(row=0, column=1, pady=5)
            
            tk.Label(frame, text="Descripción:").grid(row=1, column=0, sticky='w', pady=5)
            desc_entry = tk.Entry(frame, width=25)
            desc_entry.grid(row=1, column=1, pady=5)
            
            def guardar():
                nombre = nombre_entry.get().strip()
                if not nombre:
                    messagebox.showerror("Error", "El nombre es obligatorio")
                    return
                
                categories = load_categories()
                if any(c['nombre'] == nombre for c in categories):
                    messagebox.showerror("Error", "La categoría ya existe")
                    return
                
                new_cat = {
                    'id': new_id('cat_'),
                    'nombre': nombre,
                    'descripcion': desc_entry.get().strip(),
                    'fecha_creacion': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                }
                
                categories.append(new_cat)
                save_categories(categories)
                self.registrar_movimiento('CREAR_CATEGORIA', f'Creó categoría {nombre}')
                messagebox.showinfo("Éxito", "Categoría creada")
                dialog.destroy()
                cargar_categorias()
            
            tk.Button(dialog, text="Guardar", bg='#27ae60', fg='white', width=15, command=guardar).pack(pady=20)
        
        def eliminar_categoria():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("Aviso", "Seleccione una categoría")
                return
            
            item = tree.item(selection[0])
            cat_id = item['values'][0]
            cat_nombre = item['values'][1]
            
            # Verificar si hay productos con esta categoría
            products = load_products()
            if any(p.get('categoria_id') == cat_id for p in products):
                messagebox.showerror("Error", "No se puede eliminar. Hay productos en esta categoría")
                return
            
            if messagebox.askyesno("Confirmar", f"¿Eliminar categoría {cat_nombre}?"):
                categories = load_categories()
                categories = [c for c in categories if c['id'] != cat_id]
                save_categories(categories)
                self.registrar_movimiento('ELIMINAR_CATEGORIA', f'Eliminó categoría {cat_nombre}')
                messagebox.showinfo("Éxito", "Categoría eliminada")
                cargar_categorias()
        
        btn_frame = tk.Frame(self.content_frame, bg='#ecf0f1')
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="Crear Categoría", bg='#27ae60', fg='white', command=crear_categoria).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Eliminar", bg='#e74c3c', fg='white', command=eliminar_categoria).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Volver", bg='#95a5a6', fg='white', command=self.control_inventario).pack(side=tk.LEFT, padx=5)

    def configurar_alertas(self):
        """Configurar alertas de stock mínimo global"""
        settings = load_settings()
        current = settings.get('stock_alert_threshold', 5)
        try:
            nuevo = simpledialog.askinteger('Configurar alertas', f'Valor mínimo de alerta global (actual: {current}):', minvalue=0)
        except Exception:
            nuevo = None

        if nuevo is None:
            return

        settings['stock_alert_threshold'] = int(nuevo)
        save_settings(settings)
        messagebox.showinfo('Listo', f'Umbral de alerta global actualizado a {nuevo}')
    
    # ===== REPORTES Y SISTEMA =====
    def reportes_sistema(self):
        """Mostrar opciones de reportes"""
        self.clear_content()
        
        title = tk.Label(
            self.content_frame,
            text="REPORTES Y SISTEMA",
            font=("Arial", 18, "bold"),
            bg='#ecf0f1',
            fg='#2c3e50'
        )
        title.pack(pady=20)
        
        btn_frame = tk.Frame(self.content_frame, bg='#ecf0f1')
        btn_frame.pack(pady=20)
        
        tk.Button(
            btn_frame,
            text="Ver Historial de Movimientos",
            font=("Arial", 12),
            bg='#3498db',
            fg='white',
            width=30,
            height=2,
            relief=tk.FLAT,
            cursor="hand2",
            command=self.ver_historial
        ).pack(pady=10)
        
        tk.Button(
            btn_frame,
            text="Generar Copia de Seguridad",
            font=("Arial", 12),
            bg='#27ae60',
            fg='white',
            width=30,
            height=2,
            relief=tk.FLAT,
            cursor="hand2",
            command=self.generar_backup
        ).pack(pady=10)
    
    def ver_historial(self):
        """Ver historial de movimientos"""
        self.clear_content()
        
        title = tk.Label(
            self.content_frame,
            text="HISTORIAL DE MOVIMIENTOS",
            font=("Arial", 16, "bold"),
            bg='#ecf0f1',
            fg='#2c3e50'
        )
        title.pack(pady=10)
        
        # Filtro por usuario
        filter_frame = tk.Frame(self.content_frame, bg='#ecf0f1')
        filter_frame.pack(pady=10)
        
        tk.Label(filter_frame, text="Filtrar por usuario:", bg='#ecf0f1').pack(side=tk.LEFT, padx=5)
        
        users = load_users()
        usuarios_list = [('Todos', None)] + [(u['username'], u['id']) for u in users]
        
        user_var = tk.StringVar(value='Todos')
        user_combo = ttk.Combobox(filter_frame, textvariable=user_var, width=20, state='readonly')
        user_combo['values'] = [u[0] for u in usuarios_list]
        user_combo.pack(side=tk.LEFT, padx=5)
        
        tree_frame = tk.Frame(self.content_frame, bg='#ecf0f1')
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        scrollbar = tk.Scrollbar(tree_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        columns = ('ID', 'Usuario', 'Tipo', 'Descripción', 'Fecha')
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', yscrollcommand=scrollbar.set)
        
        for col in columns:
            tree.heading(col, text=col)
            if col == 'Descripción':
                tree.column(col, width=300)
        
        scrollbar.config(command=tree.yview)
        tree.pack(fill=tk.BOTH, expand=True)
        
        def cargar_movimientos():
            tree.delete(*tree.get_children())
            usuario_sel = user_var.get()
            
            movements = load_movements()
            
            # Filtrar por usuario si no es "Todos"
            if usuario_sel != 'Todos':
                user_id = next((u[1] for u in usuarios_list if u[0] == usuario_sel), None)
                if user_id:
                    movements = [m for m in movements if m['user_id'] == user_id]
            
            # Ordenar por fecha descendente
            movements.sort(key=lambda x: x.get('fecha', ''), reverse=True)
            
            for mov in movements:
                tree.insert('', tk.END, values=(
                    mov['id'],
                    mov.get('username', 'Desconocido'),
                    mov['tipo'],
                    mov['descripcion'],
                    mov.get('fecha', '')
                ))
        
        cargar_movimientos()
        
        btn_frame = tk.Frame(self.content_frame, bg='#ecf0f1')
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="Actualizar", bg='#3498db', fg='white', command=cargar_movimientos).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Volver", bg='#95a5a6', fg='white', command=self.reportes_sistema).pack(side=tk.LEFT, padx=5)
        
        user_combo.bind('<<ComboboxSelected>>', lambda e: cargar_movimientos())
    
    def generar_backup(self):
        """Generar copia de seguridad"""
        try:
            from pathlib import Path
            fecha = datetime.now().strftime('%Y%m%d_%H%M%S')
            # Usar DATA_DIR del proyecto
            backup_dir = DATA_DIR / 'backups'
            backup_dir.mkdir(parents=True, exist_ok=True)

            # Copiar archivos JSON desde DATA_DIR
            data_dir = DATA_DIR
            backup_subdir = backup_dir / f'backup_{fecha}'
            backup_subdir.mkdir(exist_ok=True)

            json_files = ['users.json', 'categories.json', 'products.json', 'movements.json', 'settings.json']
            for file in json_files:
                src = data_dir / file
                if src.exists():
                    shutil.copy(str(src), str(backup_subdir / file))
            
            self.registrar_movimiento('BACKUP', f'Generó copia de seguridad: backup_{fecha}')
            
            messagebox.showinfo("Éxito", f"Copia de seguridad creada en:\n{backup_subdir}")
        except Exception as e:
            messagebox.showerror("Error", f"Error al crear backup: {str(e)}")
    
    # ===== ACTUALIZAR DATOS =====
    def actualizar_datos(self):
        """Actualizar datos del usuario"""
        dialog = tk.Toplevel(self.window)
        dialog.title("Actualizar Mis Datos")
        center_modal(dialog)
        
        # Obtener datos actuales
        users = load_users()
        user_data = next((u for u in users if u['id'] == self.user_id), None)
        
        if not user_data:
            messagebox.showerror("Error", "No se pudieron cargar los datos")
            dialog.destroy()
            return
        
        tk.Label(dialog, text="ACTUALIZAR MIS DATOS", font=("Arial", 14, "bold")).pack(pady=20)
        
        frame = tk.Frame(dialog)
        frame.pack(pady=10)
        
        tk.Label(frame, text="Usuario:").grid(row=0, column=0, sticky='w', pady=5)
        tk.Label(frame, text=user_data['username'], font=("Arial", 10, "bold")).grid(row=0, column=1, sticky='w', pady=5)

        tk.Label(frame, text="Nombre:").grid(row=1, column=0, sticky='w', pady=5)
        nombre_entry = tk.Entry(frame, width=25)
        nombre_entry.insert(0, user_data.get('nombre', user_data['username']))
        nombre_entry.grid(row=1, column=1, pady=5)

        tk.Label(frame, text="Apellido:").grid(row=2, column=0, sticky='w', pady=5)
        apellido_entry = tk.Entry(frame, width=25)
        apellido_entry.insert(0, user_data.get('apellido', ''))
        apellido_entry.grid(row=2, column=1, pady=5)

        tk.Label(frame, text="Teléfono:").grid(row=3, column=0, sticky='w', pady=5)
        telefono_entry = tk.Entry(frame, width=25)
        telefono_entry.insert(0, user_data.get('telefono', ''))
        telefono_entry.grid(row=3, column=1, pady=5)

        tk.Label(frame, text="Email:").grid(row=4, column=0, sticky='w', pady=5)
        email_entry = tk.Entry(frame, width=25)
        email_entry.insert(0, user_data.get('email', ''))
        email_entry.grid(row=4, column=1, pady=5)

        tk.Label(frame, text="Cédula:").grid(row=5, column=0, sticky='w', pady=5)
        cedula_entry = tk.Entry(frame, width=25)
        cedula_entry.insert(0, user_data.get('cedula', ''))
        cedula_entry.grid(row=5, column=1, pady=5)

        tk.Label(frame, text="Nueva Contraseña:").grid(row=6, column=0, sticky='w', pady=5)
        password_entry = tk.Entry(frame, width=25, show='*')
        password_entry.grid(row=6, column=1, pady=5)
        tk.Label(frame, text="(dejar vacío para no cambiar)", font=("Arial", 8)).grid(row=7, column=0, columnspan=2, pady=0)
        
        def guardar():
            nombre = nombre_entry.get().strip()
            apellido = apellido_entry.get().strip()
            telefono = telefono_entry.get().strip()
            email = email_entry.get().strip()
            cedula = cedula_entry.get().strip()
            password = password_entry.get().strip()
            
            if not nombre:
                messagebox.showerror("Error", "El nombre no puede estar vacío")
                return
            
            if password:
                if len(password) < 6:
                    messagebox.showerror("Error", "La contraseña debe tener al menos 6 caracteres")
                    return
                salt, password_hash = _hash_password(password)
                user_data['salt'] = salt
                user_data['password'] = password_hash
                self.registrar_movimiento('ACTUALIZAR_DATOS', 'Actualizó sus datos y contraseña')
                mensaje = "Datos y contraseña actualizados correctamente"
            else:
                self.registrar_movimiento('ACTUALIZAR_DATOS', 'Actualizó sus datos')
                mensaje = "Datos actualizados correctamente"
            
            user_data['nombre'] = nombre
            user_data['apellido'] = apellido
            user_data['telefono'] = telefono
            user_data['email'] = email
            user_data['cedula'] = cedula
            
            save_users(users)
            self.nombre = nombre
            messagebox.showinfo("Éxito", mensaje)
            dialog.destroy()
            self.rebuild_ui()  # Refrescar interfaz sin duplicar widgets
        tk.Button(dialog, text="Guardar", bg='#27ae60', fg='white', width=15, command=guardar).pack(pady=20)
    
    def cerrar_sesion(self):
        """Cerrar sesión"""
        if messagebox.askyesno("Cerrar Sesión", "¿Está seguro de cerrar sesión?"):
            self.registrar_movimiento('LOGOUT', 'Cerró sesión')
            self.window.destroy()
            self.login_window.deiconify()

