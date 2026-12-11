# network-programming-kr

Курсова робота з дисципліни «Мережне програмування»: веб-сервер на Flask (з ЛБ2)
+ REST API каталогу спортивного магазину (з ЛБ3) з HTTP Basic аутентифікацією,
unit-тести на pytest і CI на GitHub Actions, який збирає Docker-образ і публікує його на Docker Hub.

## Структура

```
app/
  __init__.py   фабрика create_app(), реєструє маршрути
  auth.py       Basic Auth, користувачі у data/users.txt (логін:пароль)
  routes.py     ЛБ2: /, /health, /currency (json / xml / текст за Content-Type)
  items.py      ЛБ3: /items, /items/<id> (GET, POST, PUT, DELETE), каталог у data/products.json
data/           users.txt, products.json
tests/          test_check_fields.py - unit-тести функції check_fields()
                test_api.py          - тести маршрутів через test_client
client.py       консольний клієнт на requests (з ЛБ3)
run.py          локальний запуск без Docker
Dockerfile
.github/workflows/ci.yml
```

## Маршрути

| Метод | Шлях | Auth | Що робить |
|---|---|---|---|
| GET | `/` | ні | `Hello World!` |
| GET | `/health` | ні | `{"status": "ok"}` |
| GET | `/currency?today&key=value` | так | `USD - 41,5`; з `Content-Type: application/json` → JSON, `application/xml` → XML |
| GET | `/items` | так | весь каталог |
| POST | `/items` | так | додати товар (title, price, size, weight) |
| GET / PUT / DELETE | `/items/<id>` | так | один товар: показати / оновити / видалити |

Користувачі за замовчуванням: `admin` / `qwerty`, `manager` / `shop2026`.

## Запуск локально

    pip install -r requirements-dev.txt
    python run.py                      # http://127.0.0.1:8000
    python client.py                   # у другому терміналі

## Тести

    pytest --cov --cov-report=term-missing

## Docker

    docker build -t network-programming-kr .
    docker run --rm -p 8000:8000 network-programming-kr
    curl -u admin:qwerty http://localhost:8000/items

З Docker Hub (після успішного CI):

    docker pull <логін>/network-programming-kr:latest
    docker run --rm -p 8000:8000 <логін>/network-programming-kr:latest

## Налаштування CI (один раз)

1. На hub.docker.com: Account settings → Personal access tokens → Generate (Read & Write).
2. У репозиторії GitHub: Settings → Secrets and variables → Actions:
   - вкладка **Variables** → `DOCKERHUB_USERNAME` = логін на Docker Hub;
   - вкладка **Secrets** → `DOCKERHUB_TOKEN` = токен з п.1.
3. Push у `main` → вкладка Actions: `Tests & coverage` → `Build & push image` → `Run published image`.

Етапи конвеєра:
1. **test** - pytest + перевірка покриття (мінімум 90%);
2. **docker** - збирання образу і публікація на Docker Hub (теги `latest`, `main`, `sha-xxxxxxx`);
3. **smoke** - запуск контейнера з опублікованого образу і перевірка маршрутів через curl.
