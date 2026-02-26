import re
from datetime import datetime
from .storage import load_users

PASSWORD_POLICY = {
    "min_len": 8,
    "uppercase": True,
    "lowercase": True,
    "digits": True,
    "special": True,
    "no_spaces": True
}

def validate_password_policy(password: str) -> (bool, str):
    if PASSWORD_POLICY["no_spaces"] and (" " in password):
        return False, "La contraseña no debe contener espacios."
    if len(password) < PASSWORD_POLICY["min_len"]:
        return False, f"La contraseña debe tener al menos {PASSWORD_POLICY['min_len']} caracteres."
    if PASSWORD_POLICY["uppercase"] and not re.search(r'[A-Z]', password):
        return False, "La contraseña debe contener al menos una mayúscula."
    if PASSWORD_POLICY["lowercase"] and not re.search(r'[a-z]', password):
        return False, "La contraseña debe contener al menos una minúscula."
    if PASSWORD_POLICY["digits"] and not re.search(r'\d', password):
        return False, "La contraseña debe contener al menos un número."
    if PASSWORD_POLICY["special"] and not re.search(r'[^\w\s]', password):
        return False, "La contraseña debe contener al menos un carácter especial."
    return True, "OK"

def validate_date(date_str: str) -> bool:
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except Exception:
        return False


def recuperar_usuario(email: str) -> (bool, str):
    """Busca un usuario por su email y devuelve el username.
    Retorna (True, username) si lo encuentra, o (False, mensaje) si no.
    """
    if not email:
        return False, "Ingrese un email para la búsqueda."
    try:
        users = load_users()
        for u in users:
            if str(u.get("email", "")).lower() == email.strip().lower():
                return True, u.get("username", "")
        return False, "No se encontró un usuario asociado a ese email."
    except Exception:
        return False, "Error leyendo los datos de usuarios."
