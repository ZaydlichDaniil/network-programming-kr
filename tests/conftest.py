import base64

import pytest

from app import create_app


@pytest.fixture
def app(tmp_path):
    # кожен тест працює з власною тимчасовою папкою даних,
    # щоб не псувати справжні users.txt і products.json
    return create_app({"TESTING": True, "DATA_DIR": tmp_path})


@pytest.fixture
def client(app):
    with app.test_client() as client:
        yield client


@pytest.fixture
def auth():
    """Заголовок Basic Auth для користувача admin:qwerty."""
    token = base64.b64encode(b"admin:qwerty").decode()
    return {"Authorization": f"Basic {token}"}
