# HTTP Basic аутентифікація (як у ЛБ3): користувачі зберігаються у файлі users.txt,
# кожен рядок має вигляд  логін:пароль

from functools import wraps
from pathlib import Path

from flask import current_app, jsonify, request

DEFAULT_USERS = "admin:qwerty\nmanager:shop2026\n"


def read_users():
    """Читає users.txt і повертає словник {логін: пароль}."""
    path = Path(current_app.config["DATA_DIR"]) / "users.txt"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(DEFAULT_USERS, encoding="utf-8")

    users = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if ":" in line:
            login, password = line.strip().split(":", 1)
            users[login] = password
    return users


def auth_required(view):
    """Декоратор: пускає до маршруту тільки з правильним логіном/паролем."""
    @wraps(view)
    def wrapper(*args, **kwargs):
        creds = request.authorization
        users = read_users()
        if creds is None or users.get(creds.username) != creds.password:
            return (jsonify(error="authentication required"), 401,
                    {"WWW-Authenticate": 'Basic realm="shop"'})
        return view(*args, **kwargs)
    return wrapper
