import os
import json
import csv
import time
import hashlib
from security import load_config, encrypt_field, decrypt_field, mask_card

USERS_FILE = "users.csv"
ORDERS_FILE = "orders.csv"
MENUS_FILE = "menus.json"
LOGS_FILE = "logs.txt"

USERS_FIELDS = ["login", "password_hash", "age", "role", "phone", "email", "card", "is_banned"]

MIN_AGE = 13

def _default_menus():
    return {
        "shaurma_menu": {
            "Классическая шаурма": {"price": 150, "img": "🌯", "recipe": {"лаваш": 1, "соус": 1}},
            "Острая шаурма": {"price": 175, "img": "🌶️", "recipe": {"лаваш": 1, "соус": 1, "перец": 1}},
            "Шаурма Цезарь": {"price": 200, "img": "🥗", "recipe": {"лаваш": 1, "соус": 1, "сыр": 1}},
            "Шаурма с грибами": {"price": 175, "img": "🍄", "recipe": {"лаваш": 1, "соус": 1, "грибы": 1}},
            "Шаурма с сыром": {"price": 175, "img": "🧀", "recipe": {"лаваш": 1, "соус": 1, "сыр": 1}},
            "Авторская шаурма": {"price": 200, "img": "👨‍🍳", "recipe": {"лаваш": 1, "соус": 1, "сыр": 1, "грибы": 1, "ананасы": 1}},
            "Шаурма-бургер": {"price": 175, "img": "🍔", "recipe": {"лаваш": 1, "соус": 1, "пепперони": 1}}
        },
        "fastfud_menu": {
            "Картошка Фри": {"price": 50, "img": "🍟", "recipe": {}},
            "Нагетсы": {"price": 50, "img": "🍗", "recipe": {}},
            "Сырные шарики": {"price": 75, "img": "🧆", "recipe": {}}
        },
        "drinks_menu": {
            "Добрый Кола": {"price": 75, "img": "🥤", "recipe": {}},
            "Добрый Спрайт": {"price": 75, "img": "🥤", "recipe": {}},
            "Вода Негазированная": {"price": 35, "img": "💧", "recipe": {}},
            "Вода Газированная": {"price": 40, "img": "💦", "recipe": {}},
            "Чай Чёрный": {"price": 35, "img": "🍵", "recipe": {}},
            "Чай Зелёный": {"price": 50, "img": "🍵", "recipe": {}},
            "Морс Брусничный": {"price": 65, "img": "🍹", "recipe": {}},
            "Морс Облепиховый": {"price": 65, "img": "🍹", "recipe": {}}
        }
    }

def _load_menus():
    if os.path.exists(MENUS_FILE):
        try:
            with open(MENUS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if "shaurma_menu" not in data:
                menus = _default_menus()
                _save_menus(menus)
                return menus
            if "Авторская шаурма" in data["shaurma_menu"]:
                recipe = data["shaurma_menu"]["Авторская шаурма"].get("recipe", {})
                if "ананасы" not in recipe:
                    recipe["ананасы"] = 1
                    data["shaurma_menu"]["Авторская шаурма"]["recipe"] = recipe
                    _save_menus(data)
            return data
        except Exception:
            pass
    menus = _default_menus()
    _save_menus(menus)
    return menus

def _save_menus(menus):
    with open(MENUS_FILE, "w", encoding="utf-8") as f:
        json.dump(menus, f, ensure_ascii=False, indent=2)

_menus = _load_menus()
shaurma_menu = _menus["shaurma_menu"]
fastfud_menu = _menus["fastfud_menu"]
drinks_menu = _menus["drinks_menu"]

def _initial_ingredients():
    return {
        "лаваш": 20,
        "соус": 20,
        "сыр": 20,
        "пепперони": 20,
        "грибы": 20,
        "перец": 20,
        "ананасы": 20
    }

robot_state = {
    "status": "Ожидает заказа",
    "temperature": 22,
    "ingredients": _initial_ingredients(),
    "current_shaverma": [],
    "orders_completed": 0
}

def reset_ingredients():
    robot_state["ingredients"] = _initial_ingredients()
    robot_state["status"] = "Ингредиенты восстановлены"

def check_recipe(recipe: dict) -> bool:
    for k, v in recipe.items():
        if robot_state["ingredients"].get(k, 0) < v:
            return False
    return True

def consume_recipe(recipe: dict):
    for k, v in recipe.items():
        robot_state["ingredients"][k] -= v

def get_available_menu(menu: dict) -> dict:
    return {k: v for k, v in menu.items() if check_recipe(v["recipe"])}

def start_shaverma() -> tuple[bool, str]:
    inv = robot_state["ingredients"]
    if inv["лаваш"] <= 0 or inv["соус"] <= 0:
        return False, "Недостаточно лаваша и / или соуса"
    inv["лаваш"] -= 1
    inv["соус"] -= 1
    robot_state["current_shaverma"] = ["лаваш", "соус"]
    robot_state["status"] = "Раскатка лаваша и нанесение соуса"
    return True, "Основа для шаурмы готова"

def add_shaverma_topping(topping: str) -> tuple[bool, str]:
    if robot_state["ingredients"].get(topping, 0) <= 0:
        return False, f"Ингредиент - {topping} закончился"
    robot_state["ingredients"][topping] -= 1
    robot_state["current_shaverma"].append(topping)
    robot_state["status"] = f"Добавление - {topping}"
    return True, f"Добавлено : {topping}"

def bake_shaverma() -> tuple[bool, list]:
    if not robot_state["current_shaverma"]:
        return False, "В печи пусто, сначала соберите шаурму"
    robot_state["status"] = "Разогрев и обжарка шаурмы"
    robot_state["temperature"] = 250
    time.sleep(1.0)
    finished = list(robot_state["current_shaverma"])
    robot_state["current_shaverma"] = []
    robot_state["temperature"] = 22
    robot_state["status"] = "Ожидает заказ"
    robot_state["orders_completed"] += 1
    return True, finished

def get_status() -> dict:
    return robot_state.copy()

def restock_ingredients() -> str:
    reset_ingredients()
    return "Все ингредиенты восстановлены до максимума"

login_users = {}
current_login = None

def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def save_users():
    try:
        with open(USERS_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=USERS_FIELDS)
            writer.writeheader()
            for name, info in login_users.items():
                writer.writerow({
                    "login": name,
                    "password_hash": info.get("password_hash", ""),
                    "age": info.get("age", ""),
                    "role": info.get("role", "user"),
                    "phone": info.get("phone", ""),
                    "email": info.get("email", ""),
                    "card": info.get("card", ""),
                    "is_banned": info.get("is_banned", "0")
                })
        return True
    except Exception as e:
        print(f"не удалось сохранить пользователей: {e}")
        return False

def load_users():
    global login_users
    login_users = {}
    if not os.path.exists(USERS_FILE):
        return
    try:
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            removed = False
            for row in reader:
                age = int(row["age"]) if row.get("age") else None
                role = row.get("role", "user") or "user"
                if age is not None and age < MIN_AGE and role != "admin":
                    removed = True
                    log_action(f"удалён аккаунт младше {MIN_AGE}: {row['login']}")
                    continue
                login_users[row["login"]] = {
                    "password_hash": row.get("password_hash", ""),
                    "age": age,
                    "role": role,
                    "phone": row.get("phone", "") or "",
                    "email": row.get("email", "") or "",
                    "card": row.get("card", "") or "",
                    "is_banned": row.get("is_banned", "0") or "0"
                }
            if removed:
                save_users()
    except Exception as e:
        print(f"не удалось загрузить пользователей: {e}")

def get_current_login():
    return current_login

def set_current_login(name):
    global current_login
    current_login = name

def register(login, password, age) -> tuple[bool, str]:
    try:
        age_int = int(age)
    except ValueError:
        return False, "возраст должен быть числом"
    if age_int < MIN_AGE:
        return False, f"Обслуживание недоступно для пользователей младше {MIN_AGE} лет"
    if login in login_users:
        return False, "Такой логин уже занят"
    login_users[login] = {
        "password_hash": _hash_password(password),
        "age": age_int,
        "role": "user",
        "phone": "",
        "email": "",
        "card": "",
        "is_banned": "0"
    }
    save_users()
    log_action(f"регистрация: {login}")
    return True, f"Вы {login} успешно зарегистрирован."

def login(login_name, password) -> tuple[bool, str]:
    if login_name in login_users:
        age = login_users[login_name].get("age")
        if age is not None and age < MIN_AGE:
            delete_user(login_name)
            return False, f"Ваш аккаунт удалён: возраст меньше {MIN_AGE} лет"
        if login_users[login_name].get("is_banned") == "1":
            return False, "Ваш аккаунт заблокирован администратором"
        if login_users[login_name]["password_hash"] == _hash_password(password):
            return True, f"Добро пожаловать, {login_name}!"
    return False, "Неверный логин или пароль."

def is_admin_login(login_name, password) -> bool:
    cfg = load_config()
    return login_name == cfg["admin_login"] and password == cfg["admin_password"]

def admin_login(login_name, password) -> tuple[bool, str]:
    if is_admin_login(login_name, password):
        if login_name not in login_users:
            login_users[login_name] = {
                "password_hash": _hash_password(password),
                "age": None,
                "role": "admin",
                "phone": "",
                "email": "",
                "card": "",
                "is_banned": "0"
            }
            save_users()
        else:
            login_users[login_name]["role"] = "admin"
            save_users()
        return True, "Добро пожаловать, администратор!"
    return False, "Неверные админские данные."

def update_user_age(username, age) -> tuple[bool, str]:
    if username not in login_users:
        return False, "Пользователь не найден"
    age_int = int(age)
    if age_int < MIN_AGE and login_users[username].get("role") != "admin":
        delete_user(username)
        return False, f"Аккаунт удалён: возраст меньше {MIN_AGE} лет"
    login_users[username]["age"] = age_int
    save_users()
    return True, "Возраст обновлён"

def get_user_age(username):
    if username is None:
        return None
    return login_users.get(username, {}).get("age")

def change_username(old_name, new_name) -> tuple[bool, str]:
    if old_name not in login_users:
        return False, "Пользователь не найден"
    if new_name in login_users:
        return False, "Это имя уже занято"
    if not new_name.strip():
        return False, "Имя не может быть пустым"
    info = login_users.pop(old_name)
    login_users[new_name] = info
    save_users()
    orders = load_orders()
    for o in orders:
        if o["user"] == old_name:
            o["user"] = new_name
    _write_orders(orders)
    return True, "Имя изменено"

def set_user_phone(username, phone) -> tuple[bool, str]:
    if username not in login_users:
        return False, "Пользователь не найден"
    login_users[username]["phone"] = encrypt_field(phone)
    save_users()
    return True, "Телефон сохранён"

def set_user_email(username, email) -> tuple[bool, str]:
    if username not in login_users:
        return False, "Пользователь не найден"
    login_users[username]["email"] = encrypt_field(email)
    save_users()
    return True, "Почта сохранена"

def set_user_card(username, card) -> tuple[bool, str]:
    if username not in login_users:
        return False, "Пользователь не найден"
    digits = "".join(ch for ch in card if ch.isdigit())
    if len(digits) < 12:
        return False, "Номер карты слишком короткий"
    login_users[username]["card"] = encrypt_field(digits)
    save_users()
    return True, "Карта привязана"

def get_user_phone(username) -> str:
    if username not in login_users:
        return ""
    return decrypt_field(login_users[username].get("phone", ""))

def get_user_email(username) -> str:
    if username not in login_users:
        return ""
    return decrypt_field(login_users[username].get("email", ""))

def get_user_card_raw(username) -> str:
    if username not in login_users:
        return ""
    return decrypt_field(login_users[username].get("card", ""))

def get_user_card_masked(username) -> str:
    raw = get_user_card_raw(username)
    if not raw:
        return ""
    return mask_card(raw)

def has_card(username) -> bool:
    return bool(get_user_card_raw(username))

def delete_user(username) -> tuple[bool, str]:
    if username not in login_users:
        return False, "Пользователь не найден"
    if login_users[username].get("role") == "admin":
        return False, "Нельзя удалить администратора"
    del login_users[username]
    save_users()
    return True, "Аккаунт удалён"

def toggle_ban(username) -> tuple[bool, str]:
    if username not in login_users:
        return False, "Пользователь не найден"
    if login_users[username].get("role") == "admin":
        return False, "Нельзя забанить администратора"
    current = login_users[username].get("is_banned", "0")
    new_status = "1" if current == "0" else "0"
    login_users[username]["is_banned"] = new_status
    save_users()
    return True, "Статус бана изменён"

def change_user_role(username, new_role) -> tuple[bool, str]:
    if username not in login_users:
        return False, "Пользователь не найден"
    if new_role not in ("user", "admin"):
        return False, "Неверная роль"
    if username == current_login:
        return False, "Нельзя менять роль самому себе"
    login_users[username]["role"] = new_role
    save_users()
    log_action(f"роль {username} -> {new_role}")
    return True, f"Роль пользователя {username} изменена на {new_role}"

def get_user_role(username) -> str:
    if username is None:
        return ""
    return login_users.get(username, {}).get("role", "user")

def save_order(username, order, total):
    try:
        exists = os.path.exists(ORDERS_FILE)
        with open(ORDERS_FILE, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if not exists:
                writer.writerow(["time", "user", "items", "total"])
            items_json = json.dumps(
                [{"name": n, "price": p, "quanity": q} for n, p, q in order],
                ensure_ascii=False
            )
            writer.writerow([time.strftime("%Y-%m-%d %H:%M:%S"),
                             username if username else "гость",
                             items_json, total])
        log_action(f"заказ сохранён: {username}, сумма {total}")
        return True
    except Exception as e:
        print(f"не удалось сохранить заказ: {e}")
        return False

def load_orders() -> list:
    if not os.path.exists(ORDERS_FILE):
        return []
    result = []
    try:
        with open(ORDERS_FILE, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                result.append({
                    "time": row["time"],
                    "user": row["user"],
                    "items": json.loads(row["items"]),
                    "total": int(row["total"])
                })
    except Exception as e:
        print(f"не удалось загрузить заказы: {e}")
    return result

def _write_orders(orders: list):
    try:
        with open(ORDERS_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["time", "user", "items", "total"])
            for o in orders:
                writer.writerow([o["time"], o["user"],
                                 json.dumps(o["items"], ensure_ascii=False),
                                 o["total"]])
    except Exception as e:
        print(f"не удалось перезаписать заказы: {e}")

def get_user_orders(username) -> list:
    return [o for o in load_orders() if o["user"] == username]

def get_last_orders(n: int = 5) -> list:
    return load_orders()[-n:][::-1]

def calculate_total(order) -> int:
    total = 0
    for name, price, quanity in order:
        total += price * quanity
    return total

def get_ingredients_report() -> str:
    lines = ["Текущие ингредиенты:"]
    for k, v in robot_state["ingredients"].items():
        lines.append(f"  {k.capitalize()}: {v}")
    return "\n".join(lines)

def time_shaverma():
    print("\nЗаказ готовится...")
    for minutes in range(5, 0, -1):
        print(f"Осталось {minutes} мин.")
        time.sleep(60)
    print("Ваш заказ готов! приятного аппетита!")

def log_action(msg: str):
    try:
        with open(LOGS_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")
    except Exception:
        pass
