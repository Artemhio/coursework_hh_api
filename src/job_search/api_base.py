from __future__ import annotations

from abc import ABC, abstractmethod

from .vacancy import Vacancy


class AbstractVacancyAPI(ABC):
    """
    Абстрактный класс для работы с API сервисов с вакансиями.

    Задачи класса:
    - определить единый интерфейс подключения к API;
    - определить единый интерфейс получения вакансий по ключевому слову.
    """

    @abstractmethod
    def _connect(self) -> None:
        """
        Выполняет подключение к API.

        Конкретная реализация может, например, проверять доступность
        базового URL или выполнять пробный запрос.
        """
        raise NotImplementedError

    @abstractmethod
    def get_vacancies(self, keyword: str, pages: int = 1) -> list[Vacancy]:
        """
        Возвращает список вакансий по ключевому слову.

        :param keyword: поисковый запрос (например, 'Python разработчик').
        :param pages: количество страниц результатов API.
        :return: список объектов Vacancy.
        """
        raise NotImplementedError
