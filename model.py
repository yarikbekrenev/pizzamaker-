import os
import json
import csv
import time
import hashlib
from security import load_config

USERS_FILE = "users.csv"
ORDERS_FILE = "orders.csv"
MENUS_FILE = "menus.json"
LOGS_FILE = "logs.txt"

def _default_menus():
    return {
        "pizza_menu": {
            "Сырная пицца": 500,
            "Пицца пепперони": 700,
            "Мясная пицца": 800,
            "Пицца Маргарита": 700,
            "Пицца с ананасами": 700,
            "Авторская пицца": 750,
            "Пицца из школы": 36,
            "Микспицца (пепперони, сырная, мясная, маргарита)": 900
        },
        "fastfud_menu": {
            "Картошка Фри": 50,
            "Нагетсы": 50,
            "Сырные шарики": 75
        },
        "kids_fastfud_menu": {
            "Мини-Картошка Фри": 25,
            "Мини-Нагетсы": 25,
            "Мини-Сырные шарики": 37
        },
        "kids_menu": {
            "Мини-Сырная пицца": 300,
            "Мини-Пепперони": 400,
            "Мини-Маргарита": 400,
            "Мини-Мясная": 500
        },
        "drinks_menu": {
            "Добрый Кола": 75,
            "Добрый Спрайт": 75,
            "Вода Негазированная": 35,
            "Вода Газированная": 40,
            "Чай Чёрный": 35,
            "Чай Зелёный": 50,
            "Морс Брусничный": 65,
            "Морс Облепиховый": 65
        }
    }

def _load_menus():
    if os.path.exists(MENUS_FILE):
        try:
            with open(MENUS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    menus = _default_menus()
    _save_menus(menus)
    return menus

def _save_menus(menus):
    with open(MENUS_FILE, "w", encoding="utf-8") as f:
        json.dump(menus, f, ensure_ascii=False, indent=2)

_menus = _load_menus()
pizza_menu = _menus["pizza_menu"]
fastfud_menu = _menus["fastfud_menu"]
kids_menu = _menus["kids_menu"]
kids_fastfud_menu = _menus["kids_fastfud_menu"]
drinks_menu = _menus["drinks_menu"]

robot_state = {
    "status": "Ожидает заказа",
    "temperature": 22,
    "ingredients": {
        "лаваш": 5,
        "соус": 5,
        "сыр": 5,
        "пепперони": 3,
        "грибы": 3,
    },
    "current_shaverma": [],
    "orders_completed": 0
}

AVAILABLE_TOPPINGS = ["сыр", "пепперони", "грибы"]

INGREDIENT_REQUIREMENTS = {
    "шаурма": {"лаваш": 1, "соус": 1},
    "пицца": {"лаваш": 1, "соус": 1},
}

def ingredients_available_for(dish_name: str) -> bool:
    name_lower = dish_name.lower()
    if any(w in name_lower for w in ["кола", "спрайт", "вода", "чай", "морс"]):
        return True
    if any(w in name_lower for w in ["картошка", "нагетс", "шарики"]):
        return True
    inv = robot_state["ingredients"]
    if inv.get("лаваш", 0) <= 0 or inv.get("соус", 0) <= 0:
        return False
    for top in AVAILABLE_TOPPINGS:
        if top in name_lower and inv.get(top, 0) <= 0:
            return False
    return True

def get_available_menu(menu: dict) -> dict:
    return {k: v for k, v in menu.items() if ingredients_available_for(k)}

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
    if topping not in AVAILABLE_TOPPINGS:
        return False, f"Ингредиент {topping} не найден или не поддерживается"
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
    for item in robot_state["ingredients"]:
        robot_state["ingredients"][item] = 5
    robot_state["status"] = "Запасы пополнены"
    return "Все ингредиенты пополнены до 5 единиц"

login_users = {}
current_login = None

def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def save_users():
    try:
        with open(USERS_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["login", "password_hash", "age", "role"])
            for name, info in login_users.items():
                writer.writerow([name, info.get("password_hash", ""),
                                 info.get("age", ""), info.get("role", "user")])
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
            for row in reader:
                login_users[row["login"]] = {
                    "password_hash": row["password_hash"],
                    "age": int(row["age"]) if row["age"] else None,
                    "role": row.get("role", "user")
                }
    except Exception as e:
        print(f"не удалось загрузить пользователей: {e}")

def get_current_login():
    return current_login

def set_current_login(name):
    global current_login
    current_login = name

def register(login, password, age) -> tuple[bool, str]:
    if login in login_users:
        return False, "Такой логин уже занят"
    login_users[login] = {
        "password_hash": _hash_password(password),
        "age": int(age),
        "role": "user"
    }
    save_users()
    log_action(f"регистрация: {login}")
    return True, f"Вы {login} успешно зарегистрирован."

def login(login, password) -> tuple[bool, str]:
    if login in login_users and login_users[login]["password_hash"] == _hash_password(password):
        return True, f"Добро пожаловать, {login}!"
    return False, "Неверный логин или пароль."

def admin_login(login, password) -> tuple[bool, str]:
    cfg = load_config()
    if login == cfg["admin_login"] and password == cfg["admin_password"]:
        return True, "Добро пожаловать, администратор!"
    return False, "Неверные админские данные."

def update_user_age(username, age) -> bool:
    if username in login_users:
        login_users[username]["age"] = int(age)
        save_users()
        return True
    return False

def get_user_age(username):
    if username is None:
        return None
    return login_users.get(username, {}).get("age")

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

def get_user_orders(username) -> list:
    return [o for o in load_orders() if o["user"] == username]

def get_last_orders(n: int = 5) -> list:
    return load_orders()[-n:][::-1]

def calculate_total(order) -> int:
    total = 0
    for name, price, quanity in order:
        total += price * quanity
    return total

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
