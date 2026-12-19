import unittest
from dataclasses import FrozenInstanceError, replace
from datetime import date
from unittest.mock import patch

from catalog import (
    Book, Catalog, DuplicateIdError, InvalidItemError, ItemNotFoundError,
)

FIRST = Book("B2", "Белая гвардия", "Роман", 1925, "М. Булгаков", 320)
SECOND = Book("B1", "Белая ночь", "Стихи", 2000, "И. Иванов", 48)
THIRD = Book("B3", "Обломов", "Роман", 1859, "И. Гончаров", 640)


class BookTests(unittest.TestCase):
    def test_valid_boundaries(self):
        book = replace(FIRST, year=date.today().year, pages=1)
        self.assertEqual(book.pages, 1)
        self.assertEqual(replace(book, year=1).year, 1)

    def test_invalid_text(self):
        for field in ("item_id", "name", "category", "author"):
            for value in ("", " \t", None, 123):
                with self.subTest(field=field, value=value):
                    with self.assertRaises(InvalidItemError):
                        replace(FIRST, **{field: value})

    def test_invalid_numbers(self):
        for field in ("year", "pages"):
            for value in (0, -1, True, 2.5, "10", None):
                with self.subTest(field=field, value=value):
                    with self.assertRaises(InvalidItemError):
                        replace(FIRST, **{field: value})

    def test_future_year(self):
        with self.assertRaises(InvalidItemError):
            replace(FIRST, year=date.today().year + 1)

    def test_immutable(self):
        with self.assertRaises(FrozenInstanceError):
            FIRST.pages = -1


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.catalog = Catalog()
        self.catalog.add(FIRST)
        self.catalog.add(SECOND)
        self.catalog.add(THIRD)

    def test_add_get_remove(self):
        self.assertEqual(len(self.catalog), 3)
        self.assertIn("B1", self.catalog)
        self.assertEqual(self.catalog.get("B1"), SECOND)
        self.assertEqual(self.catalog.remove("B1"), SECOND)
        self.assertNotIn("B1", self.catalog)
        self.assertEqual(len(self.catalog), 2)

    def test_duplicate_id(self):
        with self.assertRaises(DuplicateIdError):
            self.catalog.add(replace(FIRST, name="Другая книга"))
        self.assertEqual(self.catalog.get("B2"), FIRST)

    def test_wrong_object(self):
        with self.assertRaises(InvalidItemError):
            self.catalog.add({})
        self.assertEqual(len(self.catalog), 3)

    def test_missing_get(self):
        with self.assertRaises(ItemNotFoundError):
            self.catalog.get("нет")

    def test_missing_remove(self):
        with self.assertRaises(ItemNotFoundError):
            self.catalog.remove("нет")
        self.assertEqual(len(self.catalog), 3)

    def test_category(self):
        self.assertEqual(self.catalog.find_by_category("Роман"), [FIRST, THIRD])
        self.assertEqual(self.catalog.find_by_category("роман"), [])

    def test_name(self):
        self.assertEqual(self.catalog.find_by_name("еЛАЯ"), [FIRST, SECOND])
        self.assertEqual(self.catalog.find_by_name("xyz"), [])

    def test_independent_results(self):
        self.catalog.find_by_name("белая").clear()
        self.catalog.find_by_category("Роман").clear()
        self.assertEqual(list(self.catalog), [FIRST, SECOND, THIRD])

    def test_order(self):
        self.catalog.remove("B2")
        self.catalog.add(FIRST)
        self.assertEqual(list(self.catalog), [SECOND, THIRD, FIRST])

    def test_repeat_iteration(self):
        for _ in range(2):
            self.assertEqual(list(self.catalog), [FIRST, SECOND, THIRD])

    def test_get_without_iteration(self):
        # Если get начнёт перебирать каталог, тест сразу упадёт.
        with patch.object(Catalog, "__iter__", side_effect=AssertionError("Перебор книг")):
            self.assertEqual(self.catalog.get("B3"), THIRD)

    def test_remove_updates_index_and_search(self):
        self.catalog.remove("B2")
        self.assertNotIn("B2", self.catalog)
        with self.assertRaises(ItemNotFoundError):
            self.catalog.get("B2")
        self.assertEqual(self.catalog.find_by_category("Роман"), [THIRD])
        self.assertEqual(self.catalog.find_by_name("белая"), [SECOND])
        self.assertEqual(list(self.catalog), [SECOND, THIRD])
