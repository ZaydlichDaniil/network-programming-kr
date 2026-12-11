# Додаткові тести маршрутів через тестовий клієнт Flask

import base64


def test_index_without_auth(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.data == b"Hello World!"


def test_health(client):
    resp = client.get("/health")
    assert resp.get_json() == {"status": "ok"}


def test_currency_needs_auth(client):
    resp = client.get("/currency")
    assert resp.status_code == 401
    assert "Basic" in resp.headers["WWW-Authenticate"]


def test_wrong_password(client):
    token = base64.b64encode(b"admin:wrong").decode()
    resp = client.get("/items", headers={"Authorization": f"Basic {token}"})
    assert resp.status_code == 401


def test_currency_text(client, auth):
    resp = client.get("/currency?today&key=value", headers=auth)
    assert resp.status_code == 200
    assert resp.data.decode() == "USD - 41,5"


def test_currency_json(client, auth):
    headers = dict(auth, **{"Content-Type": "application/json"})
    resp = client.get("/currency?code=eur&key=abc", headers=headers)
    assert resp.get_json() == {"currency": "EUR", "rate": 48.2, "today": False, "key": "abc"}


def test_currency_xml(client, auth):
    headers = dict(auth, **{"Content-Type": "application/xml"})
    resp = client.get("/currency?today", headers=headers)
    assert resp.mimetype == "application/xml"
    assert "<rate>41.5</rate>" in resp.data.decode()


def test_currency_unknown(client, auth):
    resp = client.get("/currency?code=GBP", headers=auth)
    assert resp.status_code == 404


def test_items_list(client, auth):
    resp = client.get("/items", headers=auth)
    assert resp.status_code == 200
    assert len(resp.get_json()) == 3


def test_items_crud(client, auth):
    new_item = {"title": "Ball", "price": 300, "size": "5", "weight": 0.4}

    resp = client.post("/items", json=new_item, headers=auth)
    assert resp.status_code == 201
    item_id = resp.get_json()["id"]
    assert item_id == 4

    resp = client.put(f"/items/{item_id}", json={"price": 250}, headers=auth)
    assert resp.get_json()["price"] == 250

    resp = client.get(f"/items/{item_id}", headers=auth)
    assert resp.get_json()["title"] == "Ball"

    resp = client.delete(f"/items/{item_id}", headers=auth)
    assert resp.status_code == 200

    resp = client.get(f"/items/{item_id}", headers=auth)
    assert resp.status_code == 404


def test_items_bad_body(client, auth):
    resp = client.post("/items", json={"title": "No price"}, headers=auth)
    assert resp.status_code == 400

    resp = client.put("/items/1", json={"price": -5}, headers=auth)
    assert resp.status_code == 400


def test_items_not_found(client, auth):
    assert client.put("/items/99", json={"price": 1}, headers=auth).status_code == 404
    assert client.delete("/items/99", headers=auth).status_code == 404
