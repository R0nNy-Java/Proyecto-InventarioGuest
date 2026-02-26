import time, re, smtplib
from email.message import EmailMessage
from .storage import load_users, save_users, verify_password, _hash_password
from .ids import new_id
from .settings import load_settings
from .logger import log

LOCK_MINUTES = 5

from core.storage import load_users, save_users, _hash_password

DEFAULT_ADMIN_USERNAME = "admin"
DEFAULT_ADMIN_PASSWORD = "admin123"

def ensure_admin_exists():
    users = load_users()
    # sólo crear si no existe un usuario con ese username
    if any(u.get('username','').lower() == DEFAULT_ADMIN_USERNAME.lower() for u in users):
        return
    salt, hashed = _hash_password(DEFAULT_ADMIN_PASSWORD)
    admin_user = {
        # IMPORTANTE: todos los menús usan user['id'].
        # Si el admin no tiene 'id', al iniciar sesión se cae al abrir el menú.
        "id": new_id('u_'),
        "nombre": "administrador",
        "username": DEFAULT_ADMIN_USERNAME,
        "email": "arielnakano@gmail.com",
        "salt": salt,
        "password": hashed,
        "role": "ADMIN",
        "failed_attempts": 0,
        "locked_until": 0 
    }
    users.append(admin_user)
    save_users(users)



def find_user(username: str):
    users = load_users()
    for u in users:
        if u["username"].lower() == username.lower():
            return u
    return None

def authenticate(username: str, password: str) -> (bool, str, dict):
    users = load_users()
    user = None
    for u in users:
        if u["username"].lower() == username.lower():
            user = u
            break
    if not user:
        log("login_failed_no_user", username)
        return False, "Usuario no encontrado.", None
    now = int(time.time())
    if user.get("locked_until", 0) > now:
        remaining = user["locked_until"] - now
        return False, f"Usuario bloqueado. Intente en {remaining//60} min.", None
    if verify_password(password, user["salt"], user["password"]):
        user["failed_attempts"] = 0
        save_users(users)
        log("login_ok", username)
        return True, "OK", user
    else:
        user["failed_attempts"] = user.get("failed_attempts", 0) + 1
        msg = "Contraseña incorrecta."
        if user["failed_attempts"] >= 3:
            user["locked_until"] = now + LOCK_MINUTES * 60
            user["failed_attempts"] = 0
            msg = f"Usuario bloqueado por {LOCK_MINUTES} minutos tras 3 intentos fallidos."
            log("login_lock", username)
        save_users(users)
        log("login_failed", username)
        return False, msg, None

def change_password(username: str, current: str, new_password: str) -> (bool, str):
    users = load_users()
    for u in users:
        if u["username"].lower() == username.lower():
            if not verify_password(current, u["salt"], u["password"]):
                return False, "La contraseña actual no es correcta."
            salt, h = _hash_password(new_password)
            u["salt"], u["password"] = salt, h
            save_users(users)
            log("password_changed", username)
            return True, "Contraseña actualizada con éxito."
    return False, "Usuario no encontrado."

def admin_create_or_update(user_data: dict) -> (bool, str):
    users = load_users()
    # update if id exists
    if user_data.get("id"):
        for u in users:
            if u["id"] == user_data["id"]:
                u.update({k:v for k,v in user_data.items() if k not in ("password_plain",)})
                if user_data.get("password_plain"):
                    salt, h = _hash_password(user_data["password_plain"])
                    u["salt"], u["password"] = salt, h
                save_users(users)
                log("admin_update_user", user_data.get("username","-"))
                return True, "Usuario actualizado."
        return False, "No se encontró el usuario a actualizar."
    # create
    from .ids import new_id
    if any(u["username"].lower()==user_data["username"].lower() for u in users):
        return False, "Ya existe un usuario con ese nombre."
    salt, h = _hash_password(user_data["password_plain"] or "Passw0rd!")
    users.append({
        "id": new_id("u_"),
        "username": user_data["username"],
        "nombre": user_data.get("nombre", user_data.get("username")),
        "apellido": user_data.get("apellido", ""),
        "telefono": user_data.get("telefono", ""),
        "email": user_data.get("email",""),
        "cedula": user_data.get("cedula",""),
        "role": user_data.get("role","AUXILIAR"),
        "salt": salt,
        "password": h,
        "failed_attempts": 0,
        "locked_until": 0
    })
    save_users(users)
    log("admin_create_user", user_data["username"])
    return True, "Usuario creado."

def admin_delete(user_id: str) -> (bool, str):
    users = load_users()
    for u in users:
        if u["id"] == user_id:
            if u["username"].lower() == "root":
                return False, "No se puede eliminar el usuario root."
            users.remove(u)
            save_users(users)
            log("admin_delete_user", u["username"])
            return True, "Usuario eliminado."
    return False, "Usuario no encontrado."


def unlock_user(username: str) -> (bool, str):
    """Desbloquea a un usuario estableciendo 'locked_until' y 'failed_attempts' a 0."""
    users = load_users()
    for u in users:
        if u.get("username", "").lower() == username.lower():
            u["locked_until"] = 0
            u["failed_attempts"] = 0
            save_users(users)
            log("admin_unlock_user", username)
            return True, f"Usuario '{u.get('username')}' desbloqueado."
    return False, "Usuario no encontrado."

def send_recovery_code(username: str) -> (bool, str):
    user = find_user(username)
    if not user:
        return False, "Usuario no encontrado."
    settings = load_settings()
    email_from = settings.get("smtp",{}).get("email","")
    password = settings.get("smtp",{}).get("password","")
    host = settings.get("smtp",{}).get("host","smtp.gmail.com")
    port = settings.get("smtp",{}).get("port",587)
    if not email_from or not password:
        # fallback: write code to file
        import random, json
        code = str(random.randint(100, 999))
        user["recovery_code"] = code
        users = load_users()
        for u in users:
            if u["username"].lower() == username.lower():
                u["recovery_code"] = code
        save_users(users)
        return True, f"Código de recuperación generado: {code} (configure SMTP para envío real)."
    # send email
    import random
    code = str(random.randint(100, 999))
    users = load_users()
    for u in users:
        if u["username"].lower()==username.lower():
            u["recovery_code"] = code
    save_users(users)
    msg = EmailMessage()
    msg['Subject'] = "Recuperación de contraseña - Inventario Guest"
    msg['From'] = email_from
    msg['To'] = user.get("email","")
    msg.set_content(f"Hola {username}, tu código de recuperación es: {code}")
    try:
        server = smtplib.SMTP(host, port, timeout=10)
        if settings.get("smtp",{}).get("use_tls", True):
            server.starttls()
        server.login(email_from, password)
        server.send_message(msg)
        server.quit()
        log("send_recovery_code", username)
        return True, "Se envió el código de recuperación a su correo."
    except Exception as e:
        return False, f"No fue posible enviar el correo: {e}"

def reset_password_with_code(username: str, code: str, new_password: str) -> (bool, str):
    users = load_users()
    for u in users:
        if u["username"].lower() == username.lower():
            if code and u.get("recovery_code") == code:
                salt, h = _hash_password(new_password)
                u["salt"], u["password"] = salt, h
                u.pop("recovery_code", None)
                save_users(users)
                log("password_reset_code", username)
                return True, "Contraseña reestablecida."
            return False, "Código inválido."
    return False, "Usuario no encontrado."
