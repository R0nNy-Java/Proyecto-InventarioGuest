import sys
import argparse
from pathlib import Path

# Ensure project package import works when running script directly
ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))

from core.storage import load_users, save_users


def unlock(username: str) -> bool:
    users = load_users()
    for u in users:
        if u.get("username","").lower() == username.lower():
            u["locked_until"] = 0
            u["failed_attempts"] = 0
            save_users(users)
            print(f"Usuario desbloqueado: {u.get('username')}")
            return True
    print("Usuario no encontrado.")
    return False


def main():
    p = argparse.ArgumentParser(description="Desbloquear usuario en data/users.json")
    p.add_argument("username", help="Nombre de usuario a desbloquear")
    args = p.parse_args()
    unlock(args.username)


if __name__ == '__main__':
    main()
