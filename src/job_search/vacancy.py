from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any, Dict, Optional


@dataclass(order=True)
class Vacancy:
    """
    Класс, представляющий вакансию, полученную с hh.ru или из локального хранилища.

    Основная логика:
    - вакансии можно сравнивать и сортировать по уровню зарплаты;
    - объект можно создать из словаря hh.ru (метод from_hh_dict);
    - объект можно сохранить в JSON и восстановить (to_dict / from_dict).
    """

    # Первое поле используется для сравнения (order=True)
    sort_index: int = field(init=False, repr=False, compare=True)

    # Основные данные вакансии
    id: str
    name: str
    url: str

    # Зарплата
    salary_from: Optional[int] = None
    salary_to: Optional[int] = None
    salary_currency: Optional[str] = None

    # Дополнительная информация
    area_name: Optional[str] = None           # Город / регион
    employer_name: Optional[str] = None       # Название компании
    requirement: Optional[str] = None         # Требования
    responsibility: Optional[str] = None      # Обязанности

    def __post_init__(self) -> None:
        """
        После инициализации объекта рассчитывает числовое значение зарплаты
        для сортировки и записывает его в поле sort_index.
        """
        self.sort_index = self._get_sort_salary()

    def _get_sort_salary(self) -> int:
        """
        Внутренний метод для вычисления «сортировочной» зарплаты.

        Логика:
        - если есть и salary_from, и salary_to — берём среднее;
        - если есть только одна граница — берём её;
        - если зарплата не указана — возвращаем 0.
        """
        if self.salary_from is not None and self.salary_to is not None:
            return (int(self.salary_from) + int(self.salary_to)) // 2
        if self.salary_from is not None:
            return int(self.salary_from)
        if self.salary_to is not None:
            return int(self.salary_to)
        return 0

    @classmethod
    def from_hh_dict(cls, data: Dict[str, Any]) -> "Vacancy":
        """
        Создаёт объект Vacancy из словаря, полученного от HH API.

        Ожидаемая структура (упрощённо):
        - id: str
        - name: str
        - alternate_url / url: str
        - salary: {from, to, currency} или None
        - area: {name}
        - employer: {name}
        - snippet: {requirement, responsibility}
        """
        salary: Dict[str, Any] = data.get("salary") or {}
        area: Dict[str, Any] = data.get("area") or {}
        employer: Dict[str, Any] = data.get("employer") or {}
        snippet: Dict[str, Any] = data.get("snippet") or {}

        salary_from = salary.get("from")
        salary_to = salary.get("to")
        currency = salary.get("currency")

        return cls(
            id=str(data.get("id", "")),
            name=data.get("name", ""),
            url=data.get("alternate_url") or data.get("url", ""),  # alternate_url более человекочитаемый
            salary_from=salary_from,
            salary_to=salary_to,
            salary_currency=currency,
            area_name=area.get("name"),
            employer_name=employer.get("name"),
            requirement=snippet.get("requirement"),
            responsibility=snippet.get("responsibility"),
        )

    def to_dict(self) -> Dict[str, Any]:
        """
        Возвращает словарь с данными вакансии для сохранения в JSON.

        Поле sort_index в словарь не попадает, так как это служебное поле.
        """
        data = asdict(self)
        data.pop("sort_index", None)
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Vacancy":
        """
        Создаёт объект Vacancy из словаря, который был ранее получен методом to_dict.
        """
        return cls(**data)
