# Sistema de Login con Gestión de Inventario

Sistema completo de autenticación de usuarios con panel de administración y gestión de inventario integrado.

## Características

### Sistema de Autenticación
- Login seguro con encriptación de contraseñas (PBKDF2-HMAC-SHA256)
- Registro de usuarios
- Recuperación de contraseña mediante código
- Bloqueo de cuenta tras intentos fallidos
-- Gestión de roles (ADMIN / JEFE_BODEGA / AUXILIAR)

### Roles y Panels

Se definen 3 roles principales:

- **ADMIN (root)**: Acceso completo al sistema — gestión de personal, inventario, reportes y backup.
- **JEFE_BODEGA**: Funciones avanzadas de bodega (recepción, ubicación, lotes y vencimientos, transferencias internas, consultas por ubicación).
- **AUXILIAR**: Operaciones diarias de bodega (entradas/salidas, cambios de ubicación, conteos físicos, reportes de daños, consulta de ubicaciones y alertas de stock crítico).

Cada rol abre un panel específico con las funcionalidades permitidas.

### Panel de Administrador
#### Gestión de Personal
- Listar usuarios y cambiar roles
- Crear nuevos usuarios
- Suspender/Eliminar cuentas
- Control de accesos

#### Control de Inventario
- **Gestión de Productos**
  - Crear, editar y eliminar productos
  - Control de stock y stock mínimo
  - Asignación de precios
  - Categorización de productos
  
- **Gestión de Categorías**
  - Crear y eliminar categorías
  - Organización del inventario

#### Reportes y Sistema
- Historial completo de movimientos
- Filtrado por usuario
- Generación de copias de seguridad
- Exportación de datos

## Estructura de Archivos

```
Login/
├── core/
│   ├── security.py       # Autenticación y seguridad
│   ├── storage.py        # Gestión de archivos JSON
│   ├── validator.py      # Validación de contraseñas
│   └── ids.py           # Generación de IDs únicos
├── data/
│   ├── users.json        # Base de datos de usuarios
│   ├── categories.json   # Categorías del inventario
│   ├── products.json     # Productos del inventario
│   ├── movements.json    # Historial de movimientos
│   └── settings.json     # Configuración del sistema
├── ui/
│   ├── login.py          # Interfaz de login
│   ├── menu_admin.py     # Panel de administrador
│   ├── menu_usuario.py   # Panel de usuario
│   └── styles.py         # Estilos de la interfaz
└── main_demo.py          # Aplicación principal

```

## Instalación

1. Instalar dependencias:
```bash
pip install -r requirements.txt
```

2. Ejecutar la aplicación:
```bash
python main_demo.py
```

## Usuarios por Defecto

### Administrador Root
- Usuario: `root`
- Contraseña: `Root@123`

### Administradores (admin1-10)
- Usuario: `admin1` a `admin10`
- Contraseña: `Admin1!23` a `Admin10!23`

### Usuarios (user1-10)
- Usuario: `user1` a `user10`
- Contraseña: `User1!23` a `User10!23`

## Política de Contraseñas

- Mínimo 8 caracteres
- Al menos una letra mayúscula
- Al menos una letra minúscula
- Al menos un número
- Al menos un carácter especial

## Almacenamiento de Datos

Todos los datos se almacenan en formato JSON en la carpeta `data/`:

- **users.json**: Información de usuarios (username, email, rol, contraseñas encriptadas)
- **categories.json**: Categorías del inventario
- **products.json**: Productos con stock, precios y categorías
- **movements.json**: Registro completo de todas las acciones del sistema

## Seguridad

- Contraseñas encriptadas con PBKDF2-HMAC-SHA256
- Salt único por usuario
- Bloqueo automático tras 3 intentos fallidos
- Registro de todos los movimientos
- Sistema de recuperación de contraseña

## Características Adicionales

- Interfaz gráfica intuitiva con Tkinter
- Diseño responsive y moderno
- Efectos hover en botones
- Notificaciones y validaciones
- Sistema de copias de seguridad
- Historial completo de actividades

## Cómo Usar

1. **Login**: Ingrese con cualquiera de los usuarios por defecto
2. **Panel de Usuario**: Los usuarios normales verán su panel con opciones para actualizar datos
3. **Panel de Administrador**: Los administradores tendrán acceso completo a:
   - Gestión de personal (crear, editar, eliminar usuarios)
   - Gestión de inventario (productos y categorías)
   - Reportes y copias de seguridad

## Desarrollado por

Sistema adaptado para funcionar con base de datos JSON, manteniendo el diseño y funcionalidad original del sistema de inventario.
