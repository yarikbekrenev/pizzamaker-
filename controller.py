import model
import view

def handle_make_robot_shaverma():
    success, msg = model.start_shaverma()
    if not success:
        view.show_error(msg)
        return
    view.show_message(msg)

    toppings = list(model.robot_state["ingredients"].keys())
    chosen = input(f"Доступные топинги - {', '.join(toppings)}\n> ").strip().lower()
    if chosen:
        for topping in chosen.split(","):
            topping = topping.strip()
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
    if model.is_admin_login(login_name, password):
        ok, msg = model.admin_login(login_name, password)
        if ok:
            model.set_current_login(login_name)
            view.show_message(msg)
            return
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
    sub = input("Выбор: ")
    if sub == "1":
        handle_login()
    elif sub == "2":
        handle_register()
    else:
        view.show_error("Неверный выбор.")

@view.check_password
def handle_show_profile():
    username = model.get_current_login()
    if not username:
        view.show_error("войдите в аккаунт, чтобы посмотреть профиль")
        return
    age = model.get_user_age(username)
    phone = model.get_user_phone(username)
    email = model.get_user_email(username)
    card = model.get_user_card_masked(username)
    view.show_profile(username, age, phone, email, card)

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

def collect_order_from_menu(menu_dict, title, is_shaurma=False):
    order = []
    keys = list(menu_dict.keys())
    is_admin = model.get_user_role(model.get_current_login()) == "admin"
    while True:
        view.show_menu_category(title, menu_dict, is_admin)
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
            info = menu_dict[name]
            price = info["price"]
            
            if is_shaurma:
                print("\nВыберите размер шаурмы:")
                print("1. 300 г (стандартный)")
                print("2. 400 г (+50 руб.)")
                size_choice = input("Размер (1/2): ")
                if size_choice == "2":
                    name += " (400 г)"
                    price += 50
                else:
                    name += " (300 г)"
            
            quanity = input(f"Сколько порций? ")
            if not quanity.isdigit():
                view.show_error("Введите число!")
                continue
            
            model.consume_recipe(info["recipe"])
            order.append((name, price, int(quanity)))
            view.show_message(f"Добавлено: {name} x{quanity}")
        else:
            view.show_error("Нет такой позиции.")
    return order

@view.require_auth
@view.print_receipt
def handle_order():
    user_age = model.get_user_age(model.get_current_login())
    full_order = []

    if user_age is not None and user_age < 12:
        view.show_message("Вам меньше 12 лет — открыто детское меню")
        full_order += collect_order_from_menu(model.get_available_menu(model.kids_shaurma), "Детская шаурма", is_shaurma=True)
        full_order += collect_order_from_menu(model.get_available_menu(model.kids_fastfud_menu), "Детский фастфуд")
        full_order += collect_order_from_menu(model.get_available_menu(model.drinks_menu), "Напитки")
    else:
        print("\nКто будет заказывать?")
        print("1. Взрослый")
        print("2. Ребёнок (детское меню)")
        who = input("выбор: ")
        if who == "1":
            full_order += collect_order_from_menu(model.get_available_menu(model.adult_shaurma), "Шаурма", is_shaurma=True)
            full_order += collect_order_from_menu(model.get_available_menu(model.fastfud_menu), "Фастфуд")
            full_order += collect_order_from_menu(model.get_available_menu(model.drinks_menu), "Напитки")
        elif who == "2":
            full_order += collect_order_from_menu(model.get_available_menu(model.kids_shaurma), "Детская шаурма", is_shaurma=True)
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
    username = model.get_current_login()
    has_card = model.has_card(username)
    if has_card:
        print("1. Наличные")
        print("2. Карта (новая)")
        print("3. Привязанная карта (" + model.get_user_card_masked(username) + ")")
    else:
        print("1. Наличные")
        print("2. Карта")
    method_pay = input("Способ оплаты: ")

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
    elif method_pay == "3" and has_card:
        view.show_message("Оплата привязанной картой прошла успешно.")
        pay_true = True
    else:
        view.show_error("Неверный способ оплаты.")

    if pay_true:
        model.save_order(username, full_order, total)
        view.show_message("Заказ принят! Робот приступает к работе.")
        return True
    view.show_error("Оплата не прошла. Заказ отменён.")
    return False

def handle_show_full_menu():
    is_admin = model.get_user_role(model.get_current_login()) == "admin"
    view.show_full_menu(
        model.get_available_menu(model.adult_shaurma),
        model.get_available_menu(model.kids_shaurma),
        model.get_available_menu(model.fastfud_menu),
        model.get_available_menu(model.kids_fastfud_menu),
        model.get_available_menu(model.drinks_menu),
        is_admin
    )

def handle_settings():
    while True:
        print("\n=== НАСТРОЙКИ ===")
        print("1. Настройки аккаунта")
        print("2. Настройки сайта")
        print("0. Назад")
        c = input("выбор: ")
        if c == "0":
            break
        elif c == "1":
            handle_account_settings()
        elif c == "2":
            handle_site_settings()
        else:
            view.show_error("неверный пункт")

def handle_account_settings():
    username = model.get_current_login()
    if not username:
        view.show_error("войдите в аккаунт")
        return
    while True:
        print("\n--- АККАУНТ ---")
        print(f"Логин: {username}")
        print("1. Сменить имя пользователя")
        print("2. Добавить / изменить телефон")
        print("3. Добавить / изменить почту")
        print("4. Привязать карту")
        print("5. Удалить аккаунт")
        print("0. Назад")
        c = input("выбор: ")
        if c == "0":
            break
        elif c == "1":
            new_name = input("Новое имя: ").strip()
            ok, msg = model.change_username(username, new_name)
            if ok:
                model.set_current_login(new_name)
                username = new_name
                view.show_message(msg)
            else:
                view.show_error(msg)
        elif c == "2":
            phone = input("Телефон: ").strip()
            ok, msg = model.set_user_phone(username, phone)
            view.show_message(msg) if ok else view.show_error(msg)
        elif c == "3":
            email = input("Почта: ").strip()
            ok, msg = model.set_user_email(username, email)
            view.show_message(msg) if ok else view.show_error(msg)
        elif c == "4":
            card = input("Номер карты: ").strip()
            ok, msg = model.set_user_card(username, card)
            view.show_message(msg) if ok else view.show_error(msg)
        elif c == "5":
            confirm = input("Точно удалить аккаунт? (да/нет): ").strip().lower()
            if confirm in ("да", "д", "yes", "y"):
                ok, msg = model.delete_user(username)
                if ok:
                    model.set_current_login(None)
                    view.show_message(msg)
                    return
                else:
                    view.show_error(msg)
        else:
            view.show_error("неверный пункт")

def handle_site_settings():
    while True:
        print("\n--- САЙТ ---")
        print("1. Сменить тему (светлая / тёмная)")
        print("2. Показать остатки ингредиентов")
        print("0. Назад")
        c = input("выбор: ")
        if c == "0":
            break
        elif c == "1":
            theme = input("Тема (light/dark): ").strip().lower()
            if theme in ("light", "dark"):
                view.show_message(f"Тема изменена на {theme}")
            else:
                view.show_error("неверная тема")
        elif c == "2":
            print(model.get_ingredients_report())
        else:
            view.show_error("неверный пункт")

def handle_admin_panel():
    user = model.get_current_login()
    if not user or model.get_user_role(user) != "admin":
        view.show_error("доступ только для администратора")
        return
    while True:
        print("\n=== АДМИН-ПАНЕЛЬ ===")
        print("1. Показать всех пользователей")
        print("2. Показать все заказы")
        print("3. Пополнить ингредиенты")
        print("4. Забанить / Разбанить пользователя")
        print("5. Логи робота")
        print("0. Назад")
        c = input("выбор: ")
        if c == "0":
            break
        if c == "1":
            for name, info in model.login_users.items():
                ban_status = "[ЗАБАНЕН]" if info.get("is_banned") == "1" else ""
                print(f" - {name} {ban_status} | возраст: {info.get('age')} | роль: {info.get('role')}")
                print(f"   телефон: {model.get_user_phone(name) or '—'}")
                print(f"   почта: {model.get_user_email(name) or '—'}")
                print(f"   карта: {model.get_user_card_masked(name) or '—'}")
        elif c == "2":
            view.show_last_orders(model.load_orders()[::-1])
        elif c == "3":
            print(model.restock_ingredients())
        elif c == "4":
            target = input("Введите логин пользователя: ").strip()
            ok, msg = model.toggle_ban(target)
            view.show_message(msg) if ok else view.show_error(msg)
        elif c == "5":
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
    return bool(user and model.get_user_role(user) == "admin")

def run_restaurant():
    model.load_users()
    model.reset_ingredients()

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
            handle_settings()
        elif menu == "9" and is_admin():
            handle_admin_panel()
        else:
            view.show_error("Неверный пункт меню.")

def run():
    run_restaurant()
