import json, os, base64, hashlib, datetime
from pathlib import Path
from .settings import BASE_DIR, load_settings
from .ids import new_id

DATA_DIR = BASE_DIR / "data"
USERS_FILE = DATA_DIR / "users.json"
PROJECTS_FILE = DATA_DIR / "projects.json"
TASKS_FILE = DATA_DIR / "tasks.json"
CATEGORIES_FILE = DATA_DIR / "categories.json"
PRODUCTS_FILE = DATA_DIR / "products.json"
MOVEMENTS_FILE = DATA_DIR / "movements.json"

def _read_json(file, default):
    try:
        if not file.exists():
            return default
        return json.loads(file.read_text(encoding="utf-8"))
    except Exception:
        return default

def _write_json(file, data):
    file.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

def load_users():
    """Carga usuarios.

    Nota: versiones anteriores creaban algunos usuarios (p.ej. 'admin') sin el campo 'id'.
    Los menús (admin/jefe/auxiliar) acceden a user['id'], así que si falta, el programa
    no abre el menú al iniciar sesión.

    Aquí hacemos una pequeña migración automática: si falta 'id', lo generamos y guardamos.
    """
    users = _read_json(USERS_FILE, [])
    changed = False
    for u in users:
        if not u.get('id'):
            u['id'] = new_id('u_')
            changed = True
        # defaults defensivos
        if 'failed_attempts' not in u:
            u['failed_attempts'] = 0
            changed = True
        if 'locked_until' not in u:
            u['locked_until'] = 0
            changed = True
    if changed:
        try:
            save_users(users)
        except Exception:
            pass
    return users

def save_users(users):
    _write_json(USERS_FILE, users)

def load_projects():
    return _read_json(PROJECTS_FILE, [])

def save_projects(projects):
    _write_json(PROJECTS_FILE, projects)

def load_tasks():
    return _read_json(TASKS_FILE, [])

def save_tasks(tasks):
    _write_json(TASKS_FILE, tasks)

def load_categories():
    return _read_json(CATEGORIES_FILE, [])

def save_categories(categories):
    _write_json(CATEGORIES_FILE, categories)

def load_products():
    return _read_json(PRODUCTS_FILE, [])

def save_products(products):
    _write_json(PRODUCTS_FILE, products)

def load_movements():
    return _read_json(MOVEMENTS_FILE, [])

def save_movements(movements):
    _write_json(MOVEMENTS_FILE, movements)

def _hash_password(plain: str, salt: bytes = None):
    if salt is None:
        salt = os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", plain.encode("utf-8"), salt, 120_000)
    return base64.b64encode(salt).decode(), base64.b64encode(dk).decode()

def verify_password(plain, salt_b64, hash_b64):
    try:
        salt = base64.b64decode(salt_b64.encode())
        dk = hashlib.pbkdf2_hmac("sha256", plain.encode("utf-8"), salt, 120_000)
        return base64.b64encode(dk).decode() == hash_b64
    except Exception:
        return False

def ensure_seed_data():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    settings = load_settings()
    if not USERS_FILE.exists():
        users = []
        # root admin (permanent)
        salt, h = _hash_password("Root@123")
        users.append({
            "id": new_id("u_"),
            "username": "root",
            "email": "root@local",
            "role": "ADMIN",
            "salt": salt,
            "password": h,
            "failed_attempts": 0,
            "locked_until": 0
        })
        # Añadir algunos usuarios de ejemplo: jefes de bodega y auxiliares
        for i in range(1, 6):
            salt, h = _hash_password(f"Jefe{i}!23")
            users.append({
                "id": new_id("u_"),
                "username": f"jefe{i}",
                "email": f"jefe{i}@example.com",
                "role": "JEFE_BODEGA",
                "salt": salt,
                "password": h,
                "failed_attempts": 0,
                "locked_until": 0
            })
        for i in range(1, 11):
            salt, h = _hash_password(f"Aux{i}!23")
            users.append({
                "id": new_id("u_"),
                "username": f"aux{i}",
                "email": f"aux{i}@example.com",
                "role": "AUXILIAR",
                "salt": salt,
                "password": h,
                "failed_attempts": 0,
                "locked_until": 0
            })
        save_users(users)
    if settings.get("seed_projects", False):
        if not PROJECTS_FILE.exists():
            import random, time
            categories = ["Educación","Tecnología","Salud","Marketing"]
            projects = []
            for i in range(1, 11):
                start = f"2025-08-{i:02d}"
                end = f"2025-09-{(i+5):02d}"
                projects.append({
                    "id": new_id("p_"),
                    "name": f"Proyecto {i}",
                    "category": categories[i % 4],
                    "start_date": start,
                    "end_date": end,
                    "responsable": f"user{((i-1)%10)+1}",
                    "progress": random.randint(0, 70)
                })
            save_projects(projects)
    if settings.get("seed_tasks", False):
        if not TASKS_FILE.exists():
            import random
            tasks = []
            projects = load_projects()
            for i in range(1, 11):
                prj = projects[(i-1) % len(projects)]
                tasks.append({
                    "id": new_id("t_"),
                    "project_id": prj["id"],
                    "title": f"Tarea {i} de {prj['name']}",
                    "description": "Descripción de tarea de ejemplo",
                    "due_date": f"2025-09-{(i+8):02d}",
                    "priority": ["Alta","Media","Baja"][i % 3],
                    "status": "Pendiente" if i % 2 else "Completada",
                    "owner": f"user{((i-1)%10)+1}"
                })
            save_tasks(tasks)
