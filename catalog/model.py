from dataclasses import dataclass
from datetime import date

from .errors import InvalidItemError


@dataclass(frozen=True)
class Book:
    item_id: str
    name: str
    category: str
    year: int
    author: str
    pages: int

    def __post_init__(self):
        for field in ("item_id", "name", "category", "author"):
            value = getattr(self, field)
            if not isinstance(value, str) or not value.strip():
                raise InvalidItemError(f"{field} должно быть непустой строкой")

        # bool в Python является подклассом int, поэтому проверяем точный тип.
        if type(self.year) is not int or not 1 <= self.year <= date.today().year:
            raise InvalidItemError("Год должен быть целым числом от 1 до текущего года")
        if type(self.pages) is not int or self.pages < 1:
            raise InvalidItemError("Количество страниц должно быть целым и положительным")
