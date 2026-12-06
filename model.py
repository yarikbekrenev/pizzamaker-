import os
import json
import time


CONFIG_FILE = "config.json"
USERS_FILE = "users.txt"
ORDERS_FILE = "orders.txt"


drinks_menu = {
    "Добрый Кола": 75,
    "Добрый Спрайт": 75,
    "Вода Негазированная": 35,
    "Вода Газированная": 40,
    "Чай Чёрный": 35,
    "Чай Зелёный": 50,
    "Морс Брусничный": 65,
    "Морс Облепиховый": 65
}
pizza_menu = {
    "Сырная пицца": 500,
    "Пицца пепперони": 700,
    "Мясная пицца": 800,
    "Пицца Маргарита": 700,
    "Пицца с ананасами": 700,
    "Авторская пицца": 750,
    "Пицца из школы": 36,
    "Микспицца (пепперони, сырная, мясная, маргарита)": 900
}
fastfud_menu = {
    "Картошка Фри": 50,
    "Нагетсы": 50,
    "Сырные шарики": 75
}
kids_fastfud_menu = {
    "Мини-Картошка Фри": 25,
    "Мини-Нагетсы": 25,
    "Мини-Сырные шарики": 37
}
kids_menu = {
    "Мини-Сырная пицца": 300,
    "Мини-Пепперони": 400,
    "Мини-Маргарита": 400,
    "Мини-Мясная": 500
}


robot_state = {
    "status": "Ожидает заказа",
    "temperature": 22,
    "ingredients": {
        "тесто": 5,
        "соус": 5,
        "сыр": 5,
        "пепперони": 3,
        "грибы": 3,
    },
    "current_pizza": [],
    "orders_completed": 0
}

AVAILABLE_TOPPINGS = ["сыр", "пепперони", "грибы"]


login_users = {}
current_login = None


def save_path_to_config(path):
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump({"path": path}, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"не удалось сохранить конфигурацию: {e}")
        return False


def load_path_from_config():
    try:
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if content:
                    data = json.loads(content)
                    return data.get("path", "")
    except Exception as e:
        print(f"не удалось загрузить конфигурацию: {e}")
    return ""


def clear_config():
    try:
        if os.path.exists(CONFIG_FILE):
            os.remove(CONFIG_FILE)
        return True
    except Exception as e:
        print(f"не удалось очистить конфигурацию: {e}")
        return False


def save_users():
    try:
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            json.dump(login_users, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"не удалось сохранить пользователей: {e}")
        return False


def load_users():
    global login_users
    try:
        if os.path.exists(USERS_FILE):
            with open(USERS_FILE, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if content:
                    raw = json.loads(content)
                    fixed = {}
                    for name, val in raw.items():
                        if isinstance(val, dict):
                            fixed[name] = {
                                "password": val.get("password", ""),
                                "age": val.get("age", None)
                            }
                        else:
                            fixed[name] = {"password": val, "age": None}
                    login_users = fixed
    except Exception as e:
        print(f"не удалось загрузить пользователей: {e}")


def get_login_users():
    return login_users


def get_current_login():
    return current_login


def set_current_login(name):
    global current_login
    current_login = name


def register(login, password, age):
    if login in login_users:
        return False, "Такой логин уже занят"
    login_users[login] = {"password": password, "age": int(age)}
    save_users()
    return True, f"Вы {login} успешно зарегистрирован."


def login(login, password):
    if login in login_users and login_users[login]["password"] == password:
        return True, f"Добро пожаловать, {login}!"
    return False, "Неверный логин или пароль."


def update_user_age(username, age):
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
        data = []
        if os.path.exists(ORDERS_FILE):
            with open(ORDERS_FILE, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if content:
                    data = json.loads(content)
        data.append({
            "user": username if username else "гость",
            "items": [{"name": n, "price": p, "quanity": q} for n, p, q in order],
            "total": total,
            "time": time.strftime("%Y-%m-%d %H:%M:%S")
        })
        with open(ORDERS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"не удалось сохранить заказ: {e}")
        return False


def load_orders():
    try:
        if os.path.exists(ORDERS_FILE):
            with open(ORDERS_FILE, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if content:
                    return json.loads(content)
    except Exception as e:
        print(f"не удалось загрузить заказы: {e}")
    return []


def get_user_orders(username):
    orders = load_orders()
    return [o for o in orders if o.get("user") == username]


def calculate_total(order):
    total = 0
    for name, price, quanity in order:
        total = total + price * quanity
    return total


def get_status():
    return robot_state.copy()


def check_base_ingredients():
    inv = robot_state["ingredients"]
    return inv["тесто"] > 0 and inv["соус"] > 0


def start_pizza():
    if not check_base_ingredients():
        return False, "Недостаточно теста и / или соуса"
    robot_state["ingredients"]["тесто"] -= 1
    robot_state["ingredients"]["соус"] -= 1
    robot_state["current_pizza"] = ["основа из теста", "томатный соус"]
    robot_state["status"] = "Раскатка теста и нанесение соуса"
    return True, "Основа для пиццы готова"


def add_topping(topping):
    if topping not in AVAILABLE_TOPPINGS:
        return False, f"Ингредиент {topping} не найден или не поддерживается"
    if robot_state["ingredients"].get(topping, 0) <= 0:
        return False, f"Ингредиент - {topping} закончился"
    robot_state["ingredients"][topping] -= 1
    robot_state["current_pizza"].append(topping)
    robot_state["status"] = f"Добавление - {topping}"
    return True, f"Добавлено : {topping}"


def bake_pizza():
    if not robot_state["current_pizza"]:
        return False, "В печи пусто, сначала соберите пиццу"
    robot_state["status"] = "Разогрев духовки и выпекание"
    robot_state["temperature"] = 250
    time.sleep(1.5)
    finished_pizza = list(robot_state["current_pizza"])
    robot_state["current_pizza"] = []
    robot_state["temperature"] = 22
    robot_state["status"] = "Ожидает заказ"
    robot_state["orders_completed"] += 1
    return True, finished_pizza


def restock_ingredients():
    for item in robot_state["ingredients"]:
        robot_state["ingredients"][item] = 5
    robot_state["status"] = "Запасы пополнены"
    return "Все ингредиенты пополнены до 5 единиц"


def time_pizza():
    print("\nЗаказ готовится...")
    for minutes in range(5, 0, -1):
        print(f"Осталось {minutes} мин.")
        time.sleep(60)
    print("Ваш заказ готов! приятного аппетита!")
