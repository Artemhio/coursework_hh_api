from __future__ import annotations

from typing import Any, List

import requests

from .vacancy import Vacancy


class HHApi:
    """
    Класс для работы с API hh.ru.

    Отвечает только за получение «сырых» вакансий с сайта hh.ru
    и преобразование их в объекты Vacancy.
    """

    BASE_URL = "https://api.hh.ru/vacancies"

    def __init__(self, per_page: int = 20) -> None:
        """
        Создаёт клиент для работы с API hh.ru.

        :param per_page: количество вакансий на одной странице ответа API.
        """
        self.per_page = per_page
        # Без User-Agent hh иногда ругается
        self.headers = {"User-Agent": "coursework-hh-api-bot"}

    def get_vacancies(self, keyword: str, pages: int = 1) -> list[Vacancy]:
        """
        Получить список вакансий по ключевому слову.

        :param keyword: поисковый запрос (например, 'Python разработчик').
        :param pages: сколько страниц результатов API нужно загрузить.
        :return: список объектов Vacancy.
        """
        all_vacancies: list[Vacancy] = []

        for page in range(pages):
            params = {
                "text": keyword,
                "page": page,
                "per_page": self.per_page,
            }

            response = requests.get(
                self.BASE_URL,
                headers=self.headers,
                params=params,
                timeout=10,
            )
            response.raise_for_status()
            data: dict[str, Any] = response.json()

            for item in data.get("items", []):
                vacancy = Vacancy.from_hh_dict(item)
                all_vacancies.append(vacancy)

            # Если страниц меньше, чем мы запросили — выходим раньше
            pages_total = data.get("pages")
            if isinstance(pages_total, int) and page >= pages_total - 1:
                break

        return all_vacancies
