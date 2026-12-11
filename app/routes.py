# Веб-сервер з ЛБ2 (Flask):
#   GET /          -> "Hello World!" (відкритий, зручно перевіряти, що сервер живий)
#   GET /health    -> {"status": "ok"} (для перевірки контейнера)
#   GET /currency  -> курс валюти, формат залежить від заголовка Content-Type
#                     (потрібна Basic-аутентифікація)

import xml.etree.ElementTree as ET

from flask import Blueprint, Response, jsonify, request

from .auth import auth_required

bp = Blueprint("main", __name__)

# курс статичний, як у ЛБ2 (п.3)
STATIC_RATES = {"USD": 41.5, "EUR": 48.2}


def build_xml(payload, root_name="response"):
    """Перетворює простий словник у XML-рядок."""
    root = ET.Element(root_name)
    for tag, value in payload.items():
        ET.SubElement(root, tag).text = str(value)
    return ET.tostring(root, encoding="unicode", xml_declaration=True)


def answer(payload, as_text):
    """Обирає формат відповіді за заголовком Content-Type запиту."""
    content_type = request.headers.get("Content-Type", "")

    if content_type.startswith("application/json"):
        return jsonify(payload)
    if content_type.startswith("application/xml"):
        return Response(build_xml(payload), mimetype="application/xml")
    # заголовка немає (або інший) - звичайний текст
    return Response(as_text, mimetype="text/plain")


@bp.get("/")
def index():
    return "Hello World!"


@bp.get("/health")
def health():
    return jsonify(status="ok")


@bp.get("/currency")
@auth_required
def currency():
    # приклад: /currency?today&key=value  або  /currency?code=EUR
    code = request.args.get("code", "USD").upper()
    extra = request.args.get("key")
    is_today = "today" in request.args

    if code not in STATIC_RATES:
        return Response(f"Unknown currency: {code}", status=404, mimetype="text/plain")

    rate = STATIC_RATES[code]
    payload = {"currency": code, "rate": rate, "today": is_today}
    if extra is not None:
        payload["key"] = extra

    text = f"{code} - {str(rate).replace('.', ',')}"
    return answer(payload, text)
