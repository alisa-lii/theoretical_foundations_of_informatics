"""Консольная программа обработки заявок сервисного центра."""

from data_structures import LinkedList, Stack, Queue, HashTable


INPUT_FILE = "lab_3/requests.txt"
REPORT_FILE = "lab_3/requests_report.txt"

ALLOWED_TYPES = {"ремонт", "консультация", "установка"}
ALLOWED_PRIORITIES = {"обычная", "срочная"}
TYPES_ORDER = ["ремонт", "консультация", "установка"]


def parse_request_line(line, line_number, seen_numbers):
    """Разбирает и проверяет одну строку входного файла."""
    parts = line.split(";")

    if len(parts) != 5:
        return None, f"Строка {line_number}: неверное количество полей."

    number_text, client, request_type, category, priority = [
        part.strip() for part in parts
    ]

    try:
        number = int(number_text)
    except ValueError:
        return None, f"Строка {line_number}: неверный формат номера заявки."

    if number <= 0:
        return None, f"Строка {line_number}: неверный формат номера заявки."

    if number in seen_numbers:
        return None, f"Строка {line_number}: повторяющийся номер заявки {number}."

    if not client:
        return None, f"Строка {line_number}: пустое обязательное поле: клиент."

    if request_type not in ALLOWED_TYPES:
        return None, (
            f"Строка {line_number}: неизвестный тип заявки: "
            f"'{request_type}'."
        )

    if not category:
        return None, f"Строка {line_number}: пустое обязательное поле: категория."

    if priority not in ALLOWED_PRIORITIES:
        return None, (
            f"Строка {line_number}: неизвестный приоритет: "
            f"'{priority}'."
        )

    request = {
        "number": number,
        "client": client,
        "type": request_type,
        "category": category,
        "priority": priority,
    }
    return request, None


def load_requests(filename=INPUT_FILE):
    """Загружает заявки, проверяет их и распределяет по очередям."""
    normal_queue = Queue()
    urgent_queue = Queue()
    errors = []
    all_requests = HashTable()
    request_stack = Stack()
    seen_numbers = set()
    correct_count = 0

    try:
        with open(filename, "r", encoding="utf-8") as file:
            lines = file.readlines()
    except FileNotFoundError:
        errors.append(f"Файл {filename} не найден.")
        return (
            normal_queue,
            urgent_queue,
            errors,
            correct_count,
            all_requests,
            request_stack,
        )
    except OSError as exc:
        errors.append(f"Не удалось прочитать файл {filename}: {exc}")
        return (
            normal_queue,
            urgent_queue,
            errors,
            correct_count,
            all_requests,
            request_stack,
        )

    for line_number, raw_line in enumerate(lines, start=1):
        line = raw_line.strip()
        if not line:
            continue

        request, error = parse_request_line(line, line_number, seen_numbers)

        if error is not None:
            errors.append(error)
            continue

        correct_count += 1
        request["arrival_index"] = correct_count

        seen_numbers.add(request["number"])
        all_requests.put(request["number"], request)
        request_stack.push(request["number"])

        if request["priority"] == "срочная":
            urgent_queue.enqueue(request)
        else:
            normal_queue.enqueue(request)

    return (
        normal_queue,
        urgent_queue,
        errors,
        correct_count,
        all_requests,
        request_stack,
    )


def service_next_request(
    normal_queue,
    urgent_queue,
    history,
    request_stack,
    all_requests,
    service_counter,
):
    """Обслуживает срочную заявку, иначе обычную."""
    if urgent_queue.is_empty() and normal_queue.is_empty():
        return None, service_counter

    if not urgent_queue.is_empty():
        request = urgent_queue.dequeue()
    else:
        request = normal_queue.dequeue()

    service_counter += 1
    request["served_order"] = service_counter

    history.append(request)
    request_stack.remove_value(request["number"])
    all_requests.put(request["number"], request)

    return request, service_counter


def cancel_request(number, normal_queue, urgent_queue, request_stack):
    """Отменяет ожидающую заявку по номеру."""
    removed_from_normal = normal_queue.remove_by_number(number)
    removed_from_urgent = urgent_queue.remove_by_number(number)

    if removed_from_normal or removed_from_urgent:
        request_stack.remove_value(number)
        return True

    return False


def cancel_last_accepted(request_stack, normal_queue, urgent_queue):
    """Снимает последнюю принятую заявку со стека и отменяет её."""
    if request_stack.is_empty():
        return None

    number = request_stack.pop()
    cancel_request(number, normal_queue, urgent_queue, request_stack)
    return number


def get_full_history(history):
    """Возвращает историю обслуживания через рекурсивный обход."""
    return LinkedList.collect_recursive(history.head)


def find_in_history_recursive(history, number):
    """Ищет заявку в истории рекурсивно по номеру."""
    return LinkedList.find_recursive(history.head, number)


def format_request(request):
    """Форматирует заявку для вывода."""
    return (
        f"{request['number']}; {request['client']}; {request['type']}; "
        f"{request['category']}; {request['priority']}"
    )


def show_queue(title, queue):
    """Выводит содержимое очереди."""
    print(f"{title}:")
    values = queue.values()

    if not values:
        print("  пусто")
        return

    for request in values:
        print("  " + format_request(request))


def build_statistics(all_requests):
    """Строит статистику по типам заявок."""
    buckets = {
        request_type: {"count": 0, "urgent": 0, "waits": []}
        for request_type in TYPES_ORDER
    }

    for request in all_requests.values():
        request_type = request.get("type")
        if request_type not in buckets:
            continue

        buckets[request_type]["count"] += 1

        if request.get("priority") == "срочная":
            buckets[request_type]["urgent"] += 1

        if "served_order" in request:
            wait = request["served_order"] - request["arrival_index"]
            if wait < 0:
                wait = 0
            buckets[request_type]["waits"].append(wait)

    statistics = {}

    for request_type in TYPES_ORDER:
        waits = buckets[request_type]["waits"]
        statistics[request_type] = {
            "count": buckets[request_type]["count"],
            "urgent": buckets[request_type]["urgent"],
            "avg_wait": sum(waits) / len(waits) if waits else None,
            "max_wait": max(waits) if waits else None,
        }

    return statistics


def get_unique_categories(all_requests):
    """Возвращает уникальные категории в алфавитном порядке."""
    categories = {
        request["category"]
        for request in all_requests.values()
    }
    return sorted(categories)


def print_statistics(statistics):
    """Выводит статистику по типам заявок."""
    for request_type in TYPES_ORDER:
        data = statistics[request_type]
        avg_wait = (
            "нет данных"
            if data["avg_wait"] is None
            else f"{data['avg_wait']:.2f}"
        )
        max_wait = (
            "нет данных"
            if data["max_wait"] is None
            else str(data["max_wait"])
        )

        print(
            f"{request_type}: всего={data['count']}, "
            f"срочных={data['urgent']}, "
            f"среднее ожидание={avg_wait}, "
            f"максимальное ожидание={max_wait}"
        )


def save_report(filename, correct_count, errors, all_requests, history):
    """Сохраняет итоговый отчёт в текстовый файл."""
    categories = get_unique_categories(all_requests)
    statistics = build_statistics(all_requests)
    served = get_full_history(history)

    lines = []
    lines.append("ОТЧЁТ ПО ЗАЯВКАМ СЕРВИСНОГО ЦЕНТРА")
    lines.append(f"Корректных записей: {correct_count}")
    lines.append(f"Некорректных записей: {len(errors)}")
    lines.append("")

    lines.append("Уникальные категории:")
    if categories:
        for category in categories:
            lines.append(f"- {category}")
    else:
        lines.append("- нет")

    lines.append("")
    lines.append("Статистика по типам заявок:")

    for request_type in TYPES_ORDER:
        data = statistics[request_type]
        avg_wait = (
            "нет данных"
            if data["avg_wait"] is None
            else f"{data['avg_wait']:.2f}"
        )
        max_wait = (
            "нет данных"
            if data["max_wait"] is None
            else str(data["max_wait"])
        )

        lines.append(
            f"{request_type}: всего={data['count']}, "
            f"срочных={data['urgent']}, "
            f"среднее ожидание={avg_wait}, "
            f"максимальное ожидание={max_wait}"
        )

    lines.append("")
    lines.append("Обслуженные заявки:")

    if served:
        for request in served:
            lines.append(format_request(request))
    else:
        lines.append("- нет")

    lines.append("")
    lines.append("Ошибки входных данных:")

    if errors:
        lines.extend(errors)
    else:
        lines.append("- нет")

    try:
        with open(filename, "w", encoding="utf-8") as file:
            file.write("\n".join(lines) + "\n")
        return True
    except OSError as exc:
        print(f"Не удалось сохранить отчёт: {exc}")
        return False


def append_one(value, target=None):
    """Тестовая функция: показывает безопасное значение по умолчанию."""
    if target is None:
        target = []
    target.append(value)
    return target


def summarize_numbers(numbers):
    """Тестовая функция: не должна изменять переданную коллекцию."""
    return sum(numbers)


def run_self_tests():
    """Автоматические проверки основных структур и функций."""
    # 1. Добавление и извлечение из очереди.
    queue = Queue()
    queue.enqueue({"number": 1})
    queue.enqueue({"number": 2})
    assert queue.dequeue()["number"] == 1

    # 2. Срочная заявка обслуживается раньше обычной.
    normal_queue = Queue()
    urgent_queue = Queue()
    history = LinkedList()
    request_stack = Stack()
    all_requests = HashTable()

    req_normal = {
        "number": 1,
        "priority": "обычная",
        "type": "ремонт",
        "arrival_index": 1,
    }
    req_urgent = {
        "number": 2,
        "priority": "срочная",
        "type": "ремонт",
        "arrival_index": 2,
    }

    normal_queue.enqueue(req_normal)
    urgent_queue.enqueue(req_urgent)
    request_stack.push(1)
    request_stack.push(2)
    all_requests.put(1, req_normal)
    all_requests.put(2, req_urgent)

    served, _ = service_next_request(
        normal_queue,
        urgent_queue,
        history,
        request_stack,
        all_requests,
        0,
    )
    assert served["number"] == 2

    # 3. Извлечение из пустой очереди выбрасывает IndexError.
    try:
        Queue().dequeue()
    except IndexError:
        pass
    else:
        raise AssertionError("dequeue пустой очереди не выбросил IndexError")

    # 4. Удаление заявки из середины очереди.
    queue = Queue()
    for number in (1, 2, 3):
        queue.enqueue({"number": number})

    assert queue.remove_by_number(2) is True
    assert [item["number"] for item in queue.values()] == [1, 3]

    # 5. Удаление отсутствующей заявки возвращает False.
    assert queue.remove_by_number(99) is False

    # 6. Снятие элемента с пустого стека выбрасывает IndexError.
    try:
        Stack().pop()
    except IndexError:
        pass
    else:
        raise AssertionError("pop пустого стека не выбросил IndexError")

    # 7. Корректность разворота связного списка.
    linked = LinkedList()
    for number in (1, 2, 3):
        linked.append({"number": number})

    linked.reverse()
    assert [item["number"] for item in linked.to_list_recursive()] == [3, 2, 1]

    # 8. Корректность рекурсивного обхода связного списка.
    linked = LinkedList()
    linked.append(10)
    linked.append(20)
    assert linked.to_list_recursive() == [10, 20]

    # 9. Отсутствие накопления состояния между вызовами.
    assert append_one(1) == [1]
    assert append_one(2) == [2]

    # 10. Неизменяемость переданной коллекции.
    numbers = [1, 2, 3]
    before = list(numbers)
    summarize_numbers(numbers)
    assert numbers == before

    # 11. Хэш-таблица и проверка неизменяемости ключа.
    table = HashTable()
    table.put(1, "one")
    assert table.get(1) == "one"

    try:
        table.put([1, 2], "bad")
    except TypeError:
        pass
    else:
        raise AssertionError("изменяемый ключ не был отвергнут")

    # 12. Рекурсивный поиск по связному списку.
    linked = LinkedList()
    linked.append({"number": 5, "client": "A"})
    linked.append({"number": 6, "client": "B"})
    assert linked.find_by_number_recursive(6)["client"] == "B"
    assert linked.find_by_number_recursive(99) is None


def main():
    """Точка входа в программу."""
    run_self_tests()
    print("Автоматические проверки пройдены.")

    (
        normal_queue,
        urgent_queue,
        errors,
        correct_count,
        all_requests,
        request_stack,
    ) = load_requests()

    history = LinkedList()
    service_counter = 0

    print(f"Загружено корректных записей: {correct_count}")

    if errors:
        print("Ошибки входных данных:")
        for error in errors:
            print("  " + error)
    else:
        print("Ошибки входных данных не обнаружены.")

    while True:
        print("\nМеню:")
        print("1. Показать заявки в очередях")
        print("2. Обслужить заявку")
        print("3. Отменить заявку по номеру")
        print("4. Отменить последнюю принятую заявку")
        print("5. Показать историю обслуживания")
        print("6. Развернуть историю")
        print("7. Показать статистику")
        print("8. Найти заявку по номеру")
        print("9. Сохранить отчёт")
        print("0. Завершить программу")

        choice = input("Выберите пункт меню: ").strip()

        if choice == "1":
            show_queue("Очередь срочных заявок", urgent_queue)
            show_queue("Обычная очередь", normal_queue)

        elif choice == "2":
            request, service_counter = service_next_request(
                normal_queue,
                urgent_queue,
                history,
                request_stack,
                all_requests,
                service_counter,
            )

            if request is None:
                print("Обе очереди пусты: обслуживать нечего.")
            else:
                print("Обслужена заявка: " + format_request(request))

        elif choice == "3":
            raw_number = input("Введите номер заявки для отмены: ").strip()

            try:
                number = int(raw_number)
            except ValueError:
                print("Номер заявки должен быть целым числом.")
                continue

            if cancel_request(number, normal_queue, urgent_queue, request_stack):
                print(f"Заявка №{number} отменена.")
            else:
                print(f"Заявка №{number} не найдена среди ожидающих.")

        elif choice == "4":
            number = cancel_last_accepted(
                request_stack,
                normal_queue,
                urgent_queue,
            )

            if number is None:
                print("Стек пуст: нет принятых заявок для отмены.")
            else:
                print(f"Снята последняя принятая заявка №{number}.")

        elif choice == "5":
            served = get_full_history(history)

            if not served:
                print("История обслуживания пуста.")
            else:
                print("История обслуживания:")
                for request in served:
                    print("  " + format_request(request))

        elif choice == "6":
            if history.is_empty():
                print("История пуста: разворачивать нечего.")
            else:
                history.reverse()
                print("История обслуживания развёрнута.")

        elif choice == "7":
            if correct_count == 0:
                print("Нет корректных записей: статистика недоступна.")
            else:
                print_statistics(build_statistics(all_requests))

        elif choice == "8":
            raw_number = input("Введите номер заявки для поиска: ").strip()

            try:
                number = int(raw_number)
            except ValueError:
                print("Номер заявки должен быть целым числом.")
                continue

            request = all_requests.get(number)

            if request is None:
                print(f"Заявка №{number} не найдена.")
            else:
                print("Найдена заявка: " + format_request(request))

        elif choice == "9":
            if save_report(
                REPORT_FILE,
                correct_count,
                errors,
                all_requests,
                history,
            ):
                print(f"Отчёт сохранён в файл {REPORT_FILE}.")

        elif choice == "0":
            print("Завершение программы.")
            break

        else:
            print("Неизвестный пункт меню. Повторите ввод.")


if __name__ == "__main__":
    main()