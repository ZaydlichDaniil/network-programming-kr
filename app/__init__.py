from pathlib import Path

from flask import Flask

# за замовчуванням дані (users.txt, products.json) лежать у папці data/ поруч з app/
DEFAULT_DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def create_app(config=None):
    """Фабрика застосунку: зручно і для тестів, і для gunicorn."""
    app = Flask(__name__)
    app.config["DATA_DIR"] = DEFAULT_DATA_DIR
    if config:
        app.config.update(config)

    from .routes import bp as main_bp      # веб-сервер з ЛБ2
    from .items import bp as items_bp      # REST API каталогу з ЛБ3
    app.register_blueprint(main_bp)
    app.register_blueprint(items_bp)
    return app
