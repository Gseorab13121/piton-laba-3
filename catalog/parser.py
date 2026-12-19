"""Разбор содержимого JSON-файла без обращения к диску."""

import json

from .errors import CorruptFileError, InvalidItemError, UnsupportedVersionError
from .model import Book

FORMAT_VERSION = 1


def parse_document(data: bytes) -> list:
    """Проверяет структуру JSON и извлекает список записей."""
    try:
        document = json.loads(data.decode("utf-8"))
    except (ValueError, RecursionError) as error:
        raise CorruptFileError("Ожидается JSON в кодировке UTF-8") from error

    if not isinstance(document, dict):
        raise CorruptFileError("В корне JSON должен быть объект")

    version = document.get("format_version")
    if type(version) is not int:
        raise CorruptFileError("Поле format_version должно быть целым числом")
    if version != FORMAT_VERSION:
        raise UnsupportedVersionError(f"Неизвестная версия {version}")

    records = document.get("items")
    if not isinstance(records, list):
        raise CorruptFileError("Поле items должно быть списком")
    return records


def parse_books(data: bytes) -> list[Book]:
    """Превращает записи в книги и сообщает номер ошибочной записи."""
    books = []
    for number, record in enumerate(parse_document(data), start=1):
        try:
            books.append(Book(**record))
        except (TypeError, InvalidItemError) as error:
            raise CorruptFileError(f"Ошибка в записи №{number}: {error}") from error
    return books
