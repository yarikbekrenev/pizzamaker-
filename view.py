def decor(input_func):
    def output_func():
        print(25 * "*")
        input_func()
        print(25 * "*")
    return output_func


@decor
def show_welcome():
    print("РОБОТ ПИЦЦЕМЕЙКЕР ЗАПУЩЕН")


@decor
def show_main_menu(current_login):
    print("Это ресторан с названием - ДТВТДатоцаоржыфколпжло")
    if current_login is None:
        print("Вы не авторизованы")
    else:
        print(f"Вы вошли как: {current_login}")
    print("1. Заказать пиццу")
    print("2. Меню")
    print("3. Логин / Регистрация")
    print("4. Выход")
    print("5. Мои заказы")
    print("6. Мой профиль")


@decor
def show_robot_menu():
    print(f"Выберите действие : \n"
          f"1 - Сделать новую пиццу \n"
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


def ask_toppings(available_toppings):
    print(f"Доступные топинги - {', '.join(available_toppings)}\n"
          f"Введите нужные ингредиенты через запятую или нажмите enter")
    raw_input = input("> ").strip().lower()
    if not raw_input:
        return []
    return [item.strip() for item in raw_input.split(",")]


def show_message(message):
    print(f"[ИНФО] - {message}")


def show_error(error_message):
    print(f"[ОШИБКА] - {error_message}")


def show_finished_pizza(ingredients_list):
    print(f"Пицца готова !\n"
          f"Состав - {', '.join(ingredients_list)}.\n"
          f"Приятного аппетита")


def show_menu_category(title, menu_dict):
    print(f"\n{title}")
    for i, (name, price) in enumerate(menu_dict.items(), start=1):
        print(f"{i}. {name} - {price} р.")
    print("0. Вернуться назад")


def show_full_menu(pizza_menu, fastfud_menu, kids_menu, kids_fastfud_menu, drinks_menu):
    show_menu_category("Пиццы", pizza_menu)
    show_menu_category("Фастфуд", fastfud_menu)
    show_menu_category("Детское меню", kids_menu)
    show_menu_category("Детский фастфуд", kids_fastfud_menu)
    show_menu_category("Напитки", drinks_menu)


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


def show_profile(username, age):
    print(f"\nпрофиль: {username}")
    if age is None:
        print("возраст: не указан")
    else:
        print(f"возраст: {age}")


def show_thanks_and_exit():
    print("приходи ещё!!!!!! до свидания! втфоврытшфыовлжафалырпыопрыволпордпллплвалпларвпррдаыпрлыдпывпрлдыволаыаолпдлыррлыалаыполп")
