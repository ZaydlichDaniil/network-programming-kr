# Локальний запуск без Docker (наприклад, з PyCharm на Windows, де gunicorn не працює)
from app import create_app

if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=8000, debug=True)
