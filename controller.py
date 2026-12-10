import model
import view

def handle_make_robot_shaverma():
    success, msg = model.start_shaverma()
    if not success:
        view.show_error(msg)
        return
    view.show_message(msg)

    chosen_toppings = view.ask_toppings(model.AVAILABLE_TOPPINGS)
    for topping in chosen_toppings:
        if topping:
            ok, top_msg = model.add_shaverma_topping(topping)
            if ok:
                view.show_message(top_msg)
            else:
                view.show_error(top_msg)

    view.show_message("Отправляем шаурму в печь ... ")
    baked, res = model.bake_shaverma()
    if baked:
        view.show_finished_shaverma(res)
    else:
        view.show_error(res)

def handle_show_robot_status():
    current_state = model.get_status()
    view.show_status(current_state)

def handle_restock():
    msg = model.restock_ingredients()
    view.show_message(msg)

def handle_login():
    login_name = input("Введите логин: ")
    password = input("Введите пароль: ")
    ok, msg = model.login(login_name, password)
    if ok:
        model.set_current_login(login_name)
        view.show_message(msg)
    else:
        view.show_error(msg)

def handle_register():
    login_name = input("Придумайте логин: ")
    password = input("Придумайте пароль: ")
    age_raw = input("Сколько вам лет? ")
    if not age_raw.isdigit():
        view.show_error("возраст должен быть числом")
        return
    ok, msg = model.register(login_name, password, age_raw)
    if ok:
        view.show_message(msg)
    else:
        view.show_error(msg)

def handle_auth_menu():
    print("1. Войти")
    print("2. Зарегистрироваться")
    print("3. Войти как администратор")
    sub = input("Выбор: ")
    if sub == "1":
        handle_login()
    elif sub == "2":
        handle_register()
    elif sub == "3":
        handle_admin_login()
    else:
        view.show_error("Неверный выбор.")

def handle_admin_login():
    login_name = input("Админ-логин: ")
    password = input("Админ-пароль: ")
    ok, msg = model.admin_login(login_name, password)
    if ok:
        model.set_current_login(login_name)
        model.login_users.setdefault(login_name, {
            "password_hash": model._hash_password(password),
            "age": 99, "role": "admin"
        })
        view.show_message(msg)
    else:
        view.show_error(msg)

@view.check_password
def handle_show_profile():
    username = model.get_current_login()
    if not username:
        view.show_error("войдите в аккаунт, чтобы посмотреть профиль")
        return
    age = model.get_user_age(username)
    view.show_profile(username, age)
    change = input("хотите изменить возраст? (да/нет): ").strip().lower()
    if change in ("да", "д", "yes", "y"):
        age_raw = input("введите новый возраст: ")
        if not age_raw.isdigit():
            view.show_error("возраст должен быть числом")
            return
        model.update_user_age(username, age_raw)
        view.show_message("возраст обновлён")

def handle_show_user_orders():
    username = model.get_current_login()
    if not username:
        view.show_error("войдите в аккаунт, чтобы посмотреть свои заказы")
        return
    user_orders = model.get_user_orders(username)
    view.show_user_orders(username, user_orders)

def handle_show_last_orders():
    orders = model.get_last_orders(5)
    view.show_last_orders(orders)

def collect_order_from_menu(menu_dict, title):
    order = []
    keys = list(menu_dict.keys())
    while True:
        view.show_menu_category(title, menu_dict)
        if not keys:
            break
        choice = input("Введите номер позиции (0 - закончить): ")
        if choice == "0":
            break
        if not choice.isdigit():
            view.show_error("Введите число!")
            continue
        idx = int(choice) - 1
        if 0 <= idx < len(keys):
            name = keys[idx]
            quanity = input(f"Сколько порций '{name}'? ")
            if not quanity.isdigit():
                view.show_error("Введите число!")
                continue
            order.append((name, menu_dict[name], int(quanity)))
            view.show_message(f"Добавлено: {name} x{quanity}")
        else:
            view.show_error("Нет такой позиции.")
    return order

@view.print_receipt
def handle_order():
    user_age = model.get_user_age(model.get_current_login())

    if user_age is not None and user_age < 12:
        view.show_message("вам меньше 12 лет — открыто детское меню")
        who = "2"
    else:
        print("\nКто будет заказывать?")
        print("1. Взрослый")
        print("2. Ребёнок (детское меню)")
        who = input("выбор: ")

    full_order = []

    if who == "1":
        full_order += collect_order_from_menu(model.get_available_menu(model.pizza_menu), "Шаурма")
        full_order += collect_order_from_menu(model.get_available_menu(model.fastfud_menu), "Фастфуд")
        full_order += collect_order_from_menu(model.get_available_menu(model.drinks_menu), "Напитки")
    elif who == "2":
        full_order += collect_order_from_menu(model.get_available_menu(model.kids_menu), "Детское меню")
        full_order += collect_order_from_menu(model.get_available_menu(model.kids_fastfud_menu), "Детский фастфуд")
        full_order += collect_order_from_menu(model.get_available_menu(model.drinks_menu), "Напитки")
    else:
        view.show_error("Неверный выбор.")
        return False

    if not full_order:
        view.show_error("Заказ пуст.")
        return False

    total = model.calculate_total(full_order)
    view.show_order(full_order, total, model.get_current_login())

    print(f"\nСумма к оплате: {total} р.")
    method_pay = input("Способ оплаты (1 - наличные, 2 - карта): ")

    pay_true = False
    if method_pay == "1":
        while True:
            try:
                cash = int(input("Введите сумму наличными: "))
            except ValueError:
                view.show_error("Введите число!")
                continue
            if cash < total:
                view.show_error("Недостаточно средств. Попробуйте снова.")
            else:
                change = cash - total
                view.show_message(f"Сдача: {change} р.")
                pay_true = True
                break
    elif method_pay == "2":
        view.show_message("Оплата картой прошла успешно.")
        pay_true = True
    else:
        view.show_error("Неверный способ оплаты.")

    if pay_true:
        model.save_order(model.get_current_login(), full_order, total)
        view.show_message("Заказ принят! Робот приступает к работе.")
        return True
    view.show_error("Оплата не прошла. Заказ отменён.")
    return False

def handle_show_full_menu():
    view.show_full_menu(
        model.get_available_menu(model.pizza_menu),
        model.get_available_menu(model.fastfud_menu),
        model.get_available_menu(model.kids_menu),
        model.get_available_menu(model.kids_fastfud_menu),
        model.get_available_menu(model.drinks_menu)
    )

def handle_admin_panel():
    user = model.get_current_login()
    if not user or model.login_users.get(user, {}).get("role") != "admin":
        view.show_error("доступ только для администратора")
        return
    while True:
        print("\n=== АДМИН-ПАНЕЛЬ ===")
        print("1. Показать всех пользователей")
        print("2. Показать все заказы")
        print("3. Пополнить ингредиенты")
        print("4. Логи робота")
        print("0. Назад")
        c = input("выбор: ")
        if c == "0":
            break
        if c == "1":
            for name, info in model.login_users.items():
                print(f" - {name} | возраст: {info.get('age')} | роль: {info.get('role')}")
        elif c == "2":
            view.show_last_orders(model.load_orders()[::-1])
        elif c == "3":
            print(model.restock_ingredients())
        elif c == "4":
            try:
                with open(model.LOGS_FILE, "r", encoding="utf-8") as f:
                    print(f.read() or "(лог пуст)")
            except FileNotFoundError:
                print("(лог пуст)")
        else:
            view.show_error("неверный пункт")

def run_robot_mode():
    view.show_welcome()
    while True:
        view.show_robot_menu()
        choice = view.ask_menu_choice()
        if choice == "1":
            handle_make_robot_shaverma()
        elif choice == "2":
            handle_show_robot_status()
        elif choice == "3":
            handle_restock()
        elif choice == "0":
            view.show_message("Выключение")
            break
        else:
            view.show_error("Неизвестная команда")

def is_admin() -> bool:
    user = model.get_current_login()
    return bool(user and model.login_users.get(user, {}).get("role") == "admin")

def run_restaurant():
    model.load_users()

    while True:
        view.show_main_menu(model.get_current_login(), is_admin())
        menu = input("Выберите: ")

        if menu == "1":
            handle_order()
        elif menu == "2":
            handle_show_full_menu()
        elif menu == "3":
            handle_auth_menu()
        elif menu == "4":
            view.show_thanks_and_exit()
            break
        elif menu == "5":
            handle_show_user_orders()
        elif menu == "6":
            handle_show_profile()
        elif menu == "7":
            handle_show_last_orders()
        elif menu == "8":
            handle_admin_panel()
        else:
            view.show_error("Неверный пункт меню.")

def run():
    run_restaurant()
