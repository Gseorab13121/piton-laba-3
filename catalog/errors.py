class CatalogError(Exception):
    """Общая ошибка каталога."""


class InvalidItemError(CatalogError):
    """Объект не прошёл проверку."""


class DuplicateIdError(CatalogError):
    """Такой идентификатор уже занят."""


class ItemNotFoundError(CatalogError):
    """Объект с таким идентификатором отсутствует."""


class UnsupportedVersionError(CatalogError):
    """Версия файла не поддерживается."""


class CorruptFileError(CatalogError):
    """Содержимое файла повреждено."""
