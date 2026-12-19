import json
import unittest
from dataclasses import asdict, replace
from pathlib import Path
from tempfile import TemporaryDirectory

from catalog import (
    Book, Catalog, CatalogError, CorruptFileError, DuplicateIdError,
    InvalidItemError, ItemNotFoundError, UnsupportedVersionError,
)


class StorageTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "books.json"
        self.catalog = Catalog()
        self.original = Book("B2", "Метель", "Повесть", 1831, "А. Пушкин", 32)
        self.catalog.add(self.original)
        self.new = asdict(replace(self.original, item_id="B1"))

    def check_failed_load(self, data, error=CorruptFileError):
        self.path.write_bytes(data)
        with self.assertRaises(error):
            self.catalog.load(self.path)
        self.assertEqual(list(self.catalog), [self.original])

    def test_round_trip(self):
        self.catalog.add(Book(**self.new))
        self.catalog.save(self.path)
        document = json.loads(self.path.read_text(encoding="utf-8"))
        self.assertEqual(document["format_version"], 1)
        restored = Catalog()
        restored.load(self.path)
        self.assertEqual(list(restored), list(self.catalog))

    def test_load_empty_replaces_old_data(self):
        Catalog().save(self.path)
        self.catalog.load(self.path)
        self.assertEqual(len(self.catalog), 0)

    def test_broken_json(self):
        for data in (b"", b'{"items":', b"\xff"):
            with self.subTest(data=data):
                self.check_failed_load(data)

    def test_invalid_structure(self):
        for document in ([], {}, {"format_version": 1}, {"format_version": 1, "items": {}}):
            with self.subTest(document=document):
                self.check_failed_load(json.dumps(document).encode())

    def test_invalid_version_type(self):
        for version in (True, "1", 1.0, None):
            with self.subTest(version=version):
                document = {"format_version": version, "items": []}
                self.check_failed_load(json.dumps(document).encode())

    def test_unknown_version(self):
        self.check_failed_load(b'{"format_version": 2, "items": []}', UnsupportedVersionError)

    def test_bad_second_record_is_atomic(self):
        for bad in (None, {}, dict(self.new, extra=5), dict(self.new, pages=0), self.new):
            with self.subTest(second=bad):
                document = {"format_version": 1, "items": [self.new, bad]}
                self.check_failed_load(json.dumps(document).encode())

    def test_invalid_middle_record(self):
        middle = dict(self.new, item_id="B3", pages=0)
        last = dict(self.new, item_id="B4")
        document = {"format_version": 1, "items": [self.new, middle, last]}
        self.check_failed_load(json.dumps(document).encode())
        self.assertEqual(self.catalog.get("B2"), self.original)
        self.assertNotIn("B1", self.catalog)
        self.assertNotIn("B4", self.catalog)

    def test_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            self.catalog.load(self.path)
        self.assertEqual(list(self.catalog), [self.original])

    def test_save_to_directory(self):
        with self.assertRaises(OSError):
            self.catalog.save(self.path.parent)

    def test_error_hierarchy(self):
        for error in (InvalidItemError, DuplicateIdError, ItemNotFoundError,
                      UnsupportedVersionError, CorruptFileError):
            self.assertTrue(issubclass(error, CatalogError))
