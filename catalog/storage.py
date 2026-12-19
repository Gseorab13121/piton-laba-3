"""Чтение и запись файлов каталога."""

import json
from dataclasses import asdict
from pathlib import Path

from .model import Book
from .parser import FORMAT_VERSION, parse_books


def read_books(path) -> list[Book]:
    data = Path(path).read_bytes()
    return parse_books(data)


def save_books(path, books) -> None:
    document = {
        "format_version": FORMAT_VERSION,
        "items": [asdict(book) for book in books],
    }
    text = json.dumps(document, ensure_ascii=False, indent=2)
    Path(path).write_text(text, encoding="utf-8")
