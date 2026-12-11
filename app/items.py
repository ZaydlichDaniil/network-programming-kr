# REST API каталогу товарів спортивного магазину з ЛБ3
#   /items        GET (весь каталог), POST (додати товар)
#   /items/<id>   GET (один товар), PUT (оновити), DELETE (видалити)
# Каталог зберігається у файлі products.json, обмін даними - JSON.
# Усі запити потребують Basic-аутентифікації.

import json
from pathlib import Path

from flask import Blueprint, current_app, jsonify, request

from .auth import auth_required

bp = Blueprint("items", __name__)

# поля, які має кожен товар (крім id)
FIELDS = ("title", "price", "size", "weight")

START_PRODUCTS = [
    {"id": 1, "title": "Running shoes", "price": 2899, "size": "42", "weight": 0.6},
    {"id": 2, "title": "Yoga mat", "price": 650, "size": "183x61", "weight": 1.2},
    {"id": 3, "title": "Dumbbell", "price": 499, "size": "5kg", "weight": 5.0},
]


# ---------- робота з файлом ----------

def catalog_path():
    return Path(current_app.config["DATA_DIR"]) / "products.json"


def load_products():
    path = catalog_path()
    if not path.exists():
        save_products(START_PRODUCTS)
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def save_products(products):
    path = catalog_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(products, fh, indent=2, ensure_ascii=False)


def find_product(products, product_id):
    for product in products:
        if product["id"] == product_id:
            return product
    return None


# ---------- перевірка тіла запиту (цю функцію покрито unit-тестами) ----------

def check_fields(body, partial=False):
    """Повертає текст помилки або None, якщо тіло запиту правильне.

    partial=True - для PUT, де можна передати не всі поля.
    """
    if not isinstance(body, dict):
        return "body must be a JSON object"
    if not partial:
        missing = [field for field in FIELDS if field not in body]
        if missing:
            return f"missing fields: {', '.join(missing)}"
    for field in ("price", "weight"):
        if field in body:
            value = body[field]
            # bool у python теж є int, тому відсікаємо його окремо
            if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
                return f"'{field}' must be a non-negative number"
    return None


def not_found(product_id):
    return jsonify(error=f"item {product_id} not found"), 404


# ---------- /items ----------

@bp.get("/items")
@auth_required
def all_products():
    return jsonify(load_products())


@bp.post("/items")
@auth_required
def add_product():
    body = request.get_json(silent=True)
    error = check_fields(body)
    if error:
        return jsonify(error=error), 400

    products = load_products()
    next_id = max((p["id"] for p in products), default=0) + 1
    product = {"id": next_id}
    product.update({field: body[field] for field in FIELDS})

    products.append(product)
    save_products(products)
    return jsonify(product), 201


# ---------- /items/<id> ----------

@bp.get("/items/<int:product_id>")
@auth_required
def show_product(product_id):
    product = find_product(load_products(), product_id)
    if product is None:
        return not_found(product_id)
    return jsonify(product)


@bp.put("/items/<int:product_id>")
@auth_required
def edit_product(product_id):
    body = request.get_json(silent=True)
    error = check_fields(body, partial=True)
    if error:
        return jsonify(error=error), 400

    products = load_products()
    product = find_product(products, product_id)
    if product is None:
        return not_found(product_id)

    for field in FIELDS:
        if field in body:
            product[field] = body[field]
    save_products(products)
    return jsonify(product)


@bp.delete("/items/<int:product_id>")
@auth_required
def remove_product(product_id):
    products = load_products()
    product = find_product(products, product_id)
    if product is None:
        return not_found(product_id)

    products.remove(product)
    save_products(products)
    return jsonify(deleted=product)
