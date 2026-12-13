def decor(input_func):
    def output_func(*args, **kwargs):
        print(25 * "*")
        input_func(*args, **kwargs)
        print(25 * "*")
    return output_func

@decor
def show_welcome():
    print("РОБОТ ШАУРМА-МЕЙКЕР ЗАПУЩЕН")

@decor
def show_main_menu(current_login, is_admin=False):
    print("Ресторан - ДТВТДатоцаоржыфколпжло")
    if current_login is None:
        print("Вы не авторизованы")
    else:
        print(f"Вы вошли как: {current_login}")
        if is_admin:
            print("(режим администратора)")
    print("1. Заказать шаурму")
    print("2. Меню")
    print("3. Логин / Регистрация")
    print("4. Выход")
    print("5. Мои заказы")
    print("6. Мой профиль")
    print("7. Последние 5 заказов")
    print("8. Настройки")
    if is_admin:
        print("9. Админка")

@decor
def show_robot_menu():
    print(f"Выберите действие : \n"
          f"1 - Сделать новую шаурму \n"
          f"2 - Посмотреть статус и запасы \n"
          f"3 - Пополнить запасы продуктов \n"
          f"0 - Выключить робота")

def show_status(state):
    print(f"___ТЕКУЩИЙ СТАТУС РОБОТА___\n"
          f"Состояние - {state['status']}\n"
          f"Температура - {state['temperature']} oC\n"
          f"Выполнено заказов - {state['orders_completed']}\n"
          f"Остатки ингредиентов -")
    for item, count in state["ingredients"].items():
        print(f" - {item.capitalize()} : {count} ед.")

def ask_menu_choice():
    return input("Ваш выбор - ").strip()

def show_message(message):
    print(f"[ИНФО] - {message}")

def show_error(error_message):
    print(f"[ОШИБКА] - {error_message}")

def show_finished_shaverma(ingredients_list):
    print(f"Шаурма готова !\n"
          f"Состав - {', '.join(ingredients_list)}.\n"
          f"Приятного аппетита")

def show_menu_category(title, menu_dict, is_admin=False):
    print(f"\n{title}")
    if not menu_dict:
        print("  (нет доступных позиций — закончились ингредиенты)")
        print("0. Вернуться назад")
        return
    for i, (name, info) in enumerate(menu_dict.items(), start=1):
        if is_admin:
            recipe_str = ", ".join(f"{k}:{v}" for k, v in info["recipe"].items()) if info["recipe"] else "—"
            print(f"{i}. {info['img']} {name} - {info['price']} р. (нужно: {recipe_str})")
        else:
            print(f"{i}. {info['img']} {name} - {info['price']} р.")
    print("0. Вернуться назад")

def show_full_menu(adult_shaurma, kids_shaurma, fastfud_menu, kids_fastfud_menu, drinks_menu, is_admin=False):
    show_menu_category("Шаурма (взрослая)", adult_shaurma, is_admin)
    show_menu_category("Шаурма (детская)", kids_shaurma, is_admin)
    show_menu_category("Фастфуд", fastfud_menu, is_admin)
    show_menu_category("Фастфуд (детский)", kids_fastfud_menu, is_admin)
    show_menu_category("Напитки", drinks_menu, is_admin)

def show_order(order, total, username):
    print("\nВаш заказ")
    if username is None:
        print("Гость")
    else:
        print(f"Клиент: {username}")
    for name, price, quanity in order:
        print(f"{name} x{quanity} = {price * quanity} р.")
    print(f"Итого: {total} р.")

def show_user_orders(username, user_orders):
    if not user_orders:
        print("у вас пока нет заказов")
        return
    print(f"\nваши заказы ({username}):")
    for i, o in enumerate(user_orders, start=1):
        print(f"\nзаказ №{i} от {o.get('time', '?')}")
        for item in o.get("items", []):
            print(f"  {item['name']} x{item['quanity']} = {item['price'] * item['quanity']} р.")
        print(f"  итого: {o.get('total', 0)} р.")

def show_last_orders(orders):
    if not orders:
        print("заказов пока нет")
        return
    print("\n=== 5 ПОСЛЕДНИХ ЗАКАЗОВ ===")
    for o in orders:
        print(f"\n{o['time']} | {o['user']} | итого: {o['total']} р.")
        for item in o["items"]:
            print(f"  {item['name']} x{item['quanity']}")

def show_profile(username, age, phone="", email="", card_masked=""):
    print(f"\nпрофиль: {username}")
    print(f"возраст: {age if age is not None else 'не указан'}")
    print(f"телефон: {phone if phone else 'не указан'}")
    print(f"почта: {email if email else 'не указана'}")
    print(f"карта: {card_masked if card_masked else 'не привязана'}")

def show_thanks_and_exit():
    print("приходи ещё!!!!!! до свидания!")

def check_age(min_age=0):
    def decorator(func):
        def wrapper(*args, **kwargs):
            import model
            age = model.get_user_age(model.get_current_login())
            if age is None:
                view_error("возраст не указан — сначала заполните профиль")
                return
            if age < min_age:
                view_error(f"доступно только с {min_age} лет")
                return
            return func(*args, **kwargs)
        return wrapper
    return decorator

def check_password(func):
    def wrapper(*args, **kwargs):
        import model
        user = model.get_current_login()
        if not user:
            view_error("сначала войдите в аккаунт")
            return
        pwd = input("Подтвердите пароль: ")
        ok, _ = model.login(user, pwd)
        if not ok:
            view_error("неверный пароль")
            return
        return func(*args, **kwargs)
    return wrapper

def require_auth(func):
    def wrapper(*args, **kwargs):
        import model
        if not model.get_current_login():
            view_error("войдите в аккаунт или зарегистрируйтесь")
            return None
        return func(*args, **kwargs)
    return wrapper

def print_receipt(func):
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        if result:
            print("\n===== ЧЕК =====")
            print(f"Время: {__import__('time').strftime('%Y-%m-%d %H:%M:%S')}")
            print("Спасибо за заказ!")
            print("===============")
        return result
    return wrapper

def view_error(msg):
    print(f"[ОШИБКА] - {msg}")
