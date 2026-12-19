from .errors import (
    CorruptFileError, DuplicateIdError, InvalidItemError, ItemNotFoundError,
)
from .model import Book
from .storage import read_books, save_books


class Catalog:
    """Словарь сохраняет порядок добавления объектов при обходе и поиске."""

    def __init__(self):
        self._items: dict[str, Book] = {}

    def add(self, item: Book) -> None:
        if not isinstance(item, Book):
            raise InvalidItemError("Объект не подходит для этого каталога")
        if item.item_id in self:
            raise DuplicateIdError(f"ID уже занят: {item.item_id}")
        self._items[item.item_id] = item

    def get(self, item_id: str) -> Book:
        if item_id not in self:
            raise ItemNotFoundError(f"Нет объекта с ID {item_id}")
        return self._items[item_id]

    def remove(self, item_id: str) -> Book:
        item = self.get(item_id)
        del self._items[item_id]
        return item

    def find_by_category(self, category: str) -> list[Book]:
        return [item for item in self if item.category == category]

    def find_by_name(self, query: str) -> list[Book]:
        query = query.casefold()
        return [item for item in self if query in item.name.casefold()]

    def __len__(self) -> int:
        return len(self._items)

    def __iter__(self):
        return iter(self._items.values())

    def __contains__(self, item_id) -> bool:
        return isinstance(item_id, str) and item_id in self._items

    def save(self, path) -> None:
        save_books(path, self)

    def load(self, path) -> None:
        # Заменяем данные только после успешной проверки всех записей.
        temporary = Catalog()
        try:
            for book in read_books(path):
                temporary.add(book)
        except DuplicateIdError as error:
            raise CorruptFileError(str(error)) from error

        self._items = temporary._items
