import json
import unittest

from catalog import Book, CorruptFileError
from catalog.parser import parse_books, parse_document


class ParserTests(unittest.TestCase):
    def test_empty_document(self):
        self.assertEqual(parse_document(b'{"format_version": 1, "items": []}'), [])

    def test_book_from_bytes(self):
        record = {
            "item_id": "B1", "name": "Метель", "category": "Повесть",
            "year": 1831, "author": "А. Пушкин", "pages": 32,
        }
        data = json.dumps({"format_version": 1, "items": [record]}, ensure_ascii=False)
        self.assertEqual(parse_books(data.encode()), [Book(**record)])

    def test_bad_record_number(self):
        with self.assertRaisesRegex(CorruptFileError, "№1"):
            parse_books(b'{"format_version": 1, "items": [{}]}')
