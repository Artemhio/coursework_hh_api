from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class APIClient(ABC):
    """Абстрактный класс для работы с API сервисов вакансий."""

    @abstractmethod
    def _connect(self) -> None:
        """Проверяет доступность API и корректность подключения."""
        raise NotImplementedError

    @abstractmethod
    def get_vacancies(
        self,
        query: str,
        per_page: int = 50,
        page: int = 0,
    ) -> list[dict[str, Any]]:
        """
        Получает список вакансий по строке поиска.

        :param query: текст поискового запроса, например 'Python'
        :param per_page: количество вакансий на странице
        :param page: номер страницы, начиная с 0
        :return: список словарей с «сырыми» данными вакансий
        """
        raise NotImplementedError
