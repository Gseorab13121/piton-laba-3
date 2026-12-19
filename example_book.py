"""Пример работы с одной книгой. Запуск: python3 example_book.py"""

from pathlib import Path
from tempfile import TemporaryDirectory

from catalog import Book, Catalog


def main():
    # Book.__init__ заполняет поля, а __post_init__ проверяет их.
    book = Book("B1", "Метель", "Повесть", 1831, "А. Пушкин", 32)
    print("Создали книгу:", book)

    # Catalog.__init__ создаёт пустой каталог.
    catalog = Catalog()
    print("Книг до добавления:", len(catalog))  # __len__

    # add() добавляет книгу. ID уже указан при создании книги.
    catalog.add(book)
    book_id = book.item_id
    print("ID добавленной книги:", book_id)
    print("Книг после добавления:", len(catalog))

    # get() находит книгу по её ID.
    found = catalog.get(book_id)
    print("Название по ID:", found.name)
    print("Автор:", found.author)
    print("Год издания:", found.year)
    print("Страниц:", found.pages)

    # __contains__ проверяет наличие ID, а __iter__ позволяет перебирать книги.
    print("Книга есть в каталоге?", book_id in catalog)
    for item in catalog:
        print("При обходе каталога нашли:", item.name)

    # Оба метода поиска возвращают список книг.
    by_category = catalog.find_by_category("Повесть")  # Точное совпадение
    print("В категории «Повесть»:", [item.name for item in by_category])

    by_name = catalog.find_by_name("МЕТ")  # Часть названия без учёта регистра
    print("По запросу «МЕТ»:", [item.name for item in by_name])

    # Работаем во временной папке, чтобы не перезаписать существующие файлы.
    with TemporaryDirectory() as folder:
        path = Path(folder) / "book.json"
        catalog.save(path)
        print("Сохранили каталог в", path.name)

        # remove() удаляет книгу из каталога и возвращает её.
        removed = catalog.remove(book_id)
        print("Удалили книгу:", removed.name)
        print("Книга есть после удаления?", book_id in catalog)
        print("Книг осталось:", len(catalog))

        # load() восстанавливает каталог из файла.
        catalog.load(path)
        restored = catalog.get(book_id)
        print("Восстановили из JSON:", restored.item_id, restored.name)
        print("Все поля совпадают с исходными?", restored == book)  # __eq__

    # При выходе из блока with временная папка и файл удаляются.


if __name__ == "__main__":
    main()
