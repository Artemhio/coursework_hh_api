from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Iterable

from .vacancy import Vacancy


class AbstractVacancyStorage(ABC):
    """
    Абстрактный класс хранилища вакансий.

    Позволяет заменить файловое хранилище на БД или другое решение,
    реализовав те же методы.
    """

    @abstractmethod
    def add_vacancies(self, vacancies: Iterable[Vacancy]) -> None:
        """
        Добавляет несколько вакансий в хранилище.

        Реализация должна избегать дублей (например, по URL).
        """
        raise NotImplementedError

    @abstractmethod
    def get_vacancies(self, **criteria) -> list[Vacancy]:
        """
        Возвращает список вакансий, отфильтрованных по критериям.

        Конкретный набор критериев зависит от реализации.
        """
        raise NotImplementedError

    @abstractmethod
    def delete_vacancy(self, vacancy: Vacancy) -> None:
        """Удаляет указанную вакансию из хранилища."""
        raise NotImplementedError
