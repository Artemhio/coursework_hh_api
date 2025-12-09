from __future__ import annotations

from typing import Any

import requests

from .api_base import AbstractVacancyAPI
from .vacancy import Vacancy


class HHApi(AbstractVacancyAPI):
    """
    Класс для работы с API hh.ru.

    Отвечает только за получение «сырых» данных с сайта hh.ru
    и преобразование их в объекты Vacancy.
    """

    BASE_URL = "https://api.hh.ru/vacancies"

    def __init__(self, per_page: int = 20) -> None:
        """
        Создаёт клиент для работы с API hh.ru.

        :param per_page: количество вакансий на одной странице ответа API.
        """
        self._per_page = per_page
        # Без User-Agent hh иногда ругается
        self._headers = {"User-Agent": "coursework-hh-api-bot"}

    def _connect(self) -> None:
        """
        Выполняет подключение к API hh.ru.

        Здесь выполняется пробный запрос к базовому URL,
        а также проверяется статус-код ответа.
        """
        response = requests.get(
            self.BASE_URL,
            headers=self._headers,
            timeout=5,
        )
        if response.status_code >= 400:
            response.raise_for_status()

    def get_vacancies(self, keyword: str, pages: int = 1) -> list[Vacancy]:
        """
        Получить список вакансий по ключевому слову.

        :param keyword: поисковый запрос (например, 'Python разработчик').
        :param pages: сколько страниц результатов API нужно загрузить.
        :return: список объектов Vacancy.
        """
        # Перед получением данных выполняем подключение к API
        self._connect()

        all_vacancies: list[Vacancy] = []

        for page in range(pages):
            params = {
                "text": keyword,
                "page": page,
                "per_page": self._per_page,
            }

            response = requests.get(
                self.BASE_URL,
                headers=self._headers,
                params=params,
                timeout=10,
            )
            response.raise_for_status()
            data: dict[str, Any] = response.json()

            # Забираем данные из ключа "items" и собираем список вакансий
            for item in data.get("items", []):
                vacancy = Vacancy.from_hh_dict(item)
                all_vacancies.append(vacancy)

            # Если страниц меньше, чем мы запросили — выходим раньше
            pages_total = data.get("pages")
            if isinstance(pages_total, int) and page >= pages_total - 1:
                break

        return all_vacancies
