from catalog import Book, Catalog, DuplicateIdError


def main():
    catalog = Catalog()
    first = Book("B2", "Капитанская дочка", "Роман", 1836, "А. Пушкин", 160)
    second = Book("B1", "Метель", "Повесть", 1831, "А. Пушкин", 32)
    catalog.add(first)
    catalog.add(second)

    print("Книг в каталоге:", len(catalog))
    print("По ID:", catalog.get("B1"))
    print("По категории:", catalog.find_by_category("Роман"))
    print("По названию:", catalog.find_by_name("МЕТ"))

    try:
        catalog.add(first)
    except DuplicateIdError as error:
        print("Повторное добавление отклонено:", error)

    catalog.save("demo_catalog.json")
    catalog.remove("B1")
    print("Есть B1 после удаления?", "B1" in catalog)
    catalog.load("demo_catalog.json")
    print("После загрузки из файла:")
    for book in catalog:
        print(book.item_id, book.name)


if __name__ == "__main__":
    main()
