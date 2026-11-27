"""Собственные реализации линейных структур данных на узлах."""


class Node:
    """Узел односвязной структуры."""

    __slots__ = ("value", "next")

    def __init__(self, value, next_node=None):
        """Создаёт узел со значением и ссылкой на следующий узел."""
        self.value = value
        self.next = next_node


class LinkedList:
    """Связный список на узлах."""

    def __init__(self):
        """Создаёт пустой связный список."""
        self.head = None
        self.tail = None
        self._size = 0

    def append(self, value):
        """Добавляет значение в конец списка."""
        node = Node(value)
        if self.head is None:
            self.head = node
            self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self._size += 1

    def is_empty(self):
        """Возвращает True, если список пуст."""
        return self.head is None

    def __len__(self):
        """Возвращает количество элементов."""
        return self._size

    @staticmethod
    def collect_recursive(node):
        """Рекурсивно собирает значения узлов, начиная с node."""
        if node is None:
            return []
        return [node.value] + LinkedList.collect_recursive(node.next)

    def to_list_recursive(self):
        """Возвращает значения списка в виде обычного списка через рекурсию."""
        return LinkedList.collect_recursive(self.head)

    @staticmethod
    def find_recursive(node, number):
        """Рекурсивно ищет заявку по номеру в узлах списка."""
        if node is None:
            return None
        value = node.value
        if isinstance(value, dict) and value.get("number") == number:
            return value
        return LinkedList.find_recursive(node.next, number)

    def find_by_number_recursive(self, number):
        """Запускает рекурсивный поиск заявки по номеру."""
        return LinkedList.find_recursive(self.head, number)

    def reverse(self):
        """Разворачивает список, меняя ссылки next."""
        if self.head is None:
            return self

        previous = None
        current = self.head
        self.tail = self.head

        while current is not None:
            next_node = current.next
            current.next = previous
            previous = current
            current = next_node

        self.head = previous
        return self

    def __repr__(self):
        """Строковое представление списка."""
        return f"LinkedList({self.to_list_recursive()!r})"


class Stack:
    """Стек на узлах."""

    def __init__(self):
        """Создаёт пустой стек."""
        self.head = None
        self._size = 0

    def push(self, value):
        """Кладёт значение на вершину стека."""
        self.head = Node(value, self.head)
        self._size += 1

    def pop(self):
        """Снимает значение с вершины стека."""
        if self.head is None:
            raise IndexError("Стек пуст")
        value = self.head.value
        self.head = self.head.next
        self._size -= 1
        return value

    def peek(self):
        """Возвращает значение с вершины без удаления."""
        if self.head is None:
            raise IndexError("Стек пуст")
        return self.head.value

    def is_empty(self):
        """Возвращает True, если стек пуст."""
        return self.head is None

    def remove_value(self, value):
        """Удаляет первое вхождение значения из стека."""
        previous = None
        current = self.head

        while current is not None:
            if current.value == value:
                if previous is None:
                    self.head = current.next
                else:
                    previous.next = current.next
                self._size -= 1
                return True
            previous = current
            current = current.next

        return False

    def values(self):
        """Возвращает значения стека от вершины к основанию."""
        result = []
        current = self.head
        while current is not None:
            result.append(current.value)
            current = current.next
        return result

    def __repr__(self):
        """Строковое представление стека."""
        return f"Stack({self.values()!r})"


class Queue:
    """Очередь на узлах."""

    def __init__(self):
        """Создаёт пустую очередь."""
        self.head = None
        self.tail = None
        self._size = 0

    def enqueue(self, value):
        """Добавляет значение в хвост очереди."""
        node = Node(value)
        if self.tail is None:
            self.head = node
            self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self._size += 1

    def dequeue(self):
        """Извлекает значение из головы очереди."""
        if self.head is None:
            raise IndexError("Очередь пуста")

        value = self.head.value
        self.head = self.head.next

        if self.head is None:
            self.tail = None

        self._size -= 1
        return value

    def is_empty(self):
        """Возвращает True, если очередь пуста."""
        return self.head is None

    def remove_value(self, value):
        """Удаляет первое вхождение значения из очереди."""
        previous = None
        current = self.head

        while current is not None:
            if current.value == value:
                if previous is None:
                    self.head = current.next
                else:
                    previous.next = current.next

                if current is self.tail:
                    self.tail = previous

                self._size -= 1
                return True

            previous = current
            current = current.next

        return False

    def remove_by_number(self, number):
        """Удаляет заявку с указанным номером из очереди."""
        previous = None
        current = self.head

        while current is not None:
            value = current.value
            if isinstance(value, dict) and value.get("number") == number:
                if previous is None:
                    self.head = current.next
                else:
                    previous.next = current.next

                if current is self.tail:
                    self.tail = previous

                self._size -= 1
                return True

            previous = current
            current = current.next

        return False

    def values(self):
        """Возвращает значения очереди от головы к хвосту."""
        result = []
        current = self.head
        while current is not None:
            result.append(current.value)
            current = current.next
        return result

    def __repr__(self):
        """Строковое представление очереди."""
        return f"Queue({self.values()!r})"


class HashTable:
    """Хэш-таблица поверх словаря с проверкой неизменяемости ключей."""

    def __init__(self):
        """Создаёт пустую хэш-таблицу."""
        self._data = {}

    @staticmethod
    def _check_key(key):
        """Проверяет, что ключ можно использовать в словаре."""
        try:
            hash(key)
        except TypeError as exc:
            raise TypeError("Ключ хэш-таблицы должен быть неизменяемым") from exc

    def put(self, key, value):
        """Добавляет или заменяет значение по ключу."""
        self._check_key(key)
        self._data[key] = value

    def get(self, key, default=None):
        """Возвращает значение по ключу или default."""
        self._check_key(key)
        return self._data.get(key, default)

    def contains(self, key):
        """Проверяет наличие ключа."""
        self._check_key(key)
        return key in self._data

    def remove(self, key):
        """Удаляет ключ, если он есть."""
        self._check_key(key)
        if key in self._data:
            del self._data[key]
            return True
        return False

    def values(self):
        """Возвращает список значений таблицы."""
        return list(self._data.values())

    def items(self):
        """Возвращает список пар ключ-значение."""
        return list(self._data.items())

    def __len__(self):
        """Возвращает количество элементов."""
        return len(self._data)

    def __repr__(self):
        """Строковое представление хэш-таблицы."""
        return f"HashTable({self._data!r})"