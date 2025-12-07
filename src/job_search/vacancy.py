from __future__ import annotations

from dataclasses import dataclass
from functools import total_ordering
from typing import Any, Dict


@total_ordering
@dataclass(slots=True)
class Vacancy:
    """
    Класс, описывающий одну вакансию.

    Атрибуты:
        title: название вакансии
        url: ссылка на вакансию
        salary: зарплата в виде целого числа (0, если не указана)
        description: краткое описание или требования
        employer: название компании-работодателя (может быть None)
    """

    title: str
    url: str
    salary: int
    description: str
    employer: str | None = None

    def __post_init__(self) -> None:
        """Выполняет валидацию полей после инициализации dataclass."""
        self.title = self._validate_str(self.title, "title")
        self.url = self._validate_str(self.url, "url")
        self.salary = self._validate_salary(self.salary)
        self.description = self._validate_str(self.description, "description")
        if self.employer is not None:
            self.employer = self._validate_str(self.employer, "employer")

    # ==== методы сравнения по зарплате ====

    def __eq__(self, other: object) -> bool:
        """Сравнение вакансий по зарплате на равенство."""
        if not isinstance(other, Vacancy):
            return NotImplemented
        return self.salary == other.salary

    def __lt__(self, other: "Vacancy") -> bool:
        """Сравнение вакансий по зарплате (меньше/больше)."""
        if not isinstance(other, Vacancy):
            return NotImplemented  # type: ignore[return-value]
        return self.salary < other.salary

    # ==== приватные методы валидации ====

    @staticmethod
    def _validate_str(value: str, field_name: str) -> str:
        """
        Проверяет, что значение — непустая строка.

        :param value: проверяемое значение
        :param field_name: имя поля (для сообщения об ошибке)
        """
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field_name} must be a non-empty string")
        return value.strip()

    @staticmethod
    def _validate_salary(value: int | None) -> int:
        """
        Приводит зарплату к целому числу и проверяет корректность.

        Если значение None — возвращает 0 (зарплата не указана).
        """
        if value is None:
            return 0
        if not isinstance(value, int) or value < 0:
            raise ValueError("salary must be a non-negative integer")
        return value

    # ==== методы конвертации ====

    def to_dict(self) -> Dict[str, Any]:
        """
        Преобразует вакансию в словарь для сохранения в JSON.

        :return: словарь с основными полями вакансии
        """
        return {
            "title": self.title,
            "url": self.url,
            "salary": self.salary,
            "description": self.description,
            "employer": self.employer,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Vacancy":
        """
        Создаёт объект Vacancy из словаря.

        Поддерживаются два формата:
        - наш собственный (title, url, description, employer, salary);
        - «сырой» формат ответа от hh.ru (name, alternate_url, snippet, employer, salary и т. д.).
        """
        raw_salary = data.get("salary")
        if isinstance(raw_salary, dict):
            # Формат hh.ru: {"from": ..., "to": ..., "currency": ...}
            num = raw_salary.get("from") or raw_salary.get("to") or 0
        else:
            num = raw_salary or 0

        employer = data.get("employer")
        if isinstance(employer, dict):
            employer_name = employer.get("name")
        else:
            employer_name = employer

        description = data.get("description")
        if not description:
            snippet = data.get("snippet") or {}
            description = " ".join(
                part for part in [snippet.get("requirement"), snippet.get("responsibility")] if part
            )

        return cls(
            title=data.get("title") or data.get("name", ""),
            url=data.get("url") or data.get("alternate_url", ""),
            salary=int(num),
            description=description or "",
            employer=employer_name,
        )
