from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any, Dict, Optional


@dataclass(order=True, init=False)
class Vacancy:
    """
    Класс, представляющий вакансию.

    Особенности реализации:
    - поддерживает простой конструктор из теста:
      Vacancy("Dev junior", "url1", 100, "desc")
    - поддерживает расширенный вариант для данных с hh.ru (через from_hh_dict / from_dict);
    - вакансии сравниваются и сортируются по уровню зарплаты.
    """

    # Первое поле используется для сравнения (order=True)
    sort_index: int = field(init=False, repr=False, compare=True)

    # ===== Простая модель (то, что использует тест) =====
    title: Optional[str] = field(default=None, compare=False)        # Название вакансии (для теста)
    url: Optional[str] = field(default=None, compare=False)          # Ссылка на вакансию
    salary: Optional[int] = field(default=None, compare=False)       # Зарплата (для теста)
    description: Optional[str] = field(default=None, compare=False)  # Описание (для теста)

    # ===== Расширенная модель для hh.ru =====
    id: Optional[str] = field(default=None, compare=False)                # ID вакансии на hh.ru
    name: Optional[str] = field(default=None, compare=False)              # Название вакансии с hh.ru
    salary_from: Optional[int] = field(default=None, compare=False)       # Нижняя граница зарплаты
    salary_to: Optional[int] = field(default=None, compare=False)         # Верхняя граница зарплаты
    salary_currency: Optional[str] = field(default=None, compare=False)   # Валюта
    area_name: Optional[str] = field(default=None, compare=False)         # Город / регион
    employer_name: Optional[str] = field(default=None, compare=False)     # Название компании
    requirement: Optional[str] = field(default=None, compare=False)       # Требования
    responsibility: Optional[str] = field(default=None, compare=False)    # Обязанности

    # ------------------------------------------------------------------
    # Инициализация
    # ------------------------------------------------------------------
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        """
        Универсальный конструктор.

        Поддерживает два варианта использования:

        1) Простой (из теста):
           Vacancy(title, url, salary, description)

        2) Расширенный (через ключевые аргументы), например:
           Vacancy(
               id="123",
               name="Python-разработчик",
               url="https://...",
               salary_from=100000,
               salary_to=150000,
               ...
           )
        """
        # Инициализируем все поля значениями по умолчанию
        self.title = None
        self.url = None
        self.salary = None
        self.description = None

        self.id = None
        self.name = None
        self.salary_from = None
        self.salary_to = None
        self.salary_currency = None
        self.area_name = None
        self.employer_name = None
        self.requirement = None
        self.responsibility = None

        # Вариант 1: конструктор из теста — 4 позиционных аргумента
        if len(args) == 4 and not kwargs:
            title_arg, url_arg, salary_arg, desc_arg = args

            self.title = str(title_arg)
            self.url = str(url_arg)
            self.salary = int(salary_arg)
            self.description = str(desc_arg)

            # Для совместимости с hh-полями дублируем в name / requirement
            self.name = self.title
            self.requirement = self.description
            self.salary_from = self.salary
            self.salary_to = self.salary

        else:
            # Вариант 2: инициализация через ключевые аргументы
            allowed_fields = {
                "title",
                "url",
                "salary",
                "description",
                "id",
                "name",
                "salary_from",
                "salary_to",
                "salary_currency",
                "area_name",
                "employer_name",
                "requirement",
                "responsibility",
            }

            for key, value in kwargs.items():
                if key in allowed_fields:
                    setattr(self, key, value)
                else:
                    # Неизвестные поля просто игнорируем
                    continue

        # После заполнения полей рассчитываем sort_index
        self.sort_index = self._get_sort_salary()

    # ------------------------------------------------------------------
    # Внутренняя логика зарплаты / сортировки
    # ------------------------------------------------------------------
    def _get_sort_salary(self) -> int:
        """
        Внутренний метод для вычисления «сортировочной» зарплаты.

        Логика:
        - если задано поле salary (вариант из теста) — используем его;
        - иначе, если есть и salary_from, и salary_to — берём среднее;
        - иначе, если есть одна граница — берём её;
        - если зарплата не указана — возвращаем 0.
        """
        if self.salary is not None:
            try:
                return int(self.salary)
            except (TypeError, ValueError):
                return 0

        if self.salary_from is not None and self.salary_to is not None:
            try:
                return (int(self.salary_from) + int(self.salary_to)) // 2
            except (TypeError, ValueError):
                return 0

        if self.salary_from is not None:
            try:
                return int(self.salary_from)
            except (TypeError, ValueError):
                return 0

        if self.salary_to is not None:
            try:
                return int(self.salary_to)
            except (TypeError, ValueError):
                return 0

        return 0

    # ------------------------------------------------------------------
    # Работа с данными hh.ru / словарями
    # ------------------------------------------------------------------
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
            url=data.get("alternate_url") or data.get("url", ""),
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
