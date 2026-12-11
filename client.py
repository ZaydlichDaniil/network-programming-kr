# Консольний клієнт до REST API каталогу (з ЛБ3, п.2b), бібліотека requests
# Спочатку запустити сервер (локально або з Docker-контейнера) на порту 8000

import requests

API = "http://127.0.0.1:8000/items"

session = requests.Session()        # одна сесія - логін/пароль задаємо один раз
session.auth = ("admin", "qwerty")


def show(resp):
    """Друкує статус і тіло відповіді."""
    try:
        body = resp.json()
    except ValueError:          # напр. Flask віддав HTML-сторінку 404
        body = resp.text.strip()[:100]
    print(f"[{resp.status_code}]", body)


def print_catalog():
    resp = session.get(API)
    if resp.status_code != 200:
        show(resp)
        return
    print(f"\n{'id':<4}{'title':<20}{'price':>8}  {'size':<10}{'weight':>6}")
    for p in resp.json():
        print(f"{p['id']:<4}{p['title']:<20}{p['price']:>8}  {p['size']:<10}{p['weight']:>6}")


def ask_product(partial=False):
    """Зчитує поля товару з клавіатури. При оновленні порожнє поле пропускається."""
    fields = {}
    for field in ("title", "price", "size", "weight"):
        value = input(f"{field}: ").strip()
        if not value and partial:
            continue
        if field in ("price", "weight"):
            number = float(value)
            value = int(number) if number.is_integer() else number
        fields[field] = value
    return fields


def main():
    menu = ("\n1 - каталог\n2 - товар за id\n3 - додати\n"
            "4 - оновити\n5 - видалити\n6 - змінити логін\n0 - вихід")
    while True:
        print(menu)
        cmd = input("> ").strip()
        try:
            if cmd == "1":
                print_catalog()
            elif cmd == "2":
                show(session.get(f"{API}/{input('id: ')}"))
            elif cmd == "3":
                show(session.post(API, json=ask_product()))
            elif cmd == "4":
                product_id = input("id: ")
                print("(Enter - залишити поле без змін)")
                show(session.put(f"{API}/{product_id}", json=ask_product(partial=True)))
            elif cmd == "5":
                show(session.delete(f"{API}/{input('id: ')}"))
            elif cmd == "6":
                session.auth = (input("login: "), input("password: "))
            elif cmd == "0":
                break
        except ValueError:
            print("Ціна і вага мають бути числами")
        except requests.ConnectionError:
            print("Сервер не запущений")


if __name__ == "__main__":
    main()
