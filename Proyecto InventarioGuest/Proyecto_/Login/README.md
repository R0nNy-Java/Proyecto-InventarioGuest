Paquete extraído: login mínimo

Contenido:
- `ui/login.py` : interfaz de login, registro, recuperación y cambio de contraseña.
- `core/security.py` : lógica de autenticación y recuperación.
- `core/storage.py` : persistencia simple en `data/users.json` y funciones de hashing.
- `core/validator.py` : política de contraseñas.
- `ui/dialogs.py`, `ui/styles.py`, `ui/utils.py` : diálogos, estilos y utilidades UI.
- `core/tts.py`, `core/logger.py`, `core/settings.py`, `core/ids.py` : dependencias mínimas.
- `main_demo.py` : demo para ejecutar la UI.

Instrucciones rápidas:

1) Desde la carpeta `extracted_login` ejecuta:

```bash
python main_demo.py
```

2) Se creará `data/users.json` si no existe; el usuario `root` con contraseña `Root@123` estará disponible.

Notas:
- Si quieres integrar en otro proyecto, copia la carpeta `ui` y `core` o adapta los imports (actualmente usan el paquete `core` como módulo hermano).
- Para envío real de emails configure `data/settings.json` o edite `core/settings.py`.
