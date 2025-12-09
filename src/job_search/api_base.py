from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List

from .vacancy import Vacancy


class AbstractVacancyAPI(ABC):
    """
    Абстрактный класс для работы с API сервисов с вакансиями.

    Конкретные реализации (например, HHApi) должны уметь
    получать список вакансий по ключевому слову.
    """

    @abstractmethod
    def get_vacancies(self, keyword: str, pages: int = 1) -> List[Vacancy]:
        """
        Получить список вакансий по ключевому слову.

        :param keyword: поисковый запрос
        :param pages: количество страниц выборки
        :return: список объектов Vacancy
        """
        raise NotImplementedError
