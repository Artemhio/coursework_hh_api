from __future__ import annotations

from typing import Any, List
import requests

from .vacancy import Vacancy
from .api_base import AbstractVacancyAPI


class HHApi(AbstractVacancyAPI):
    """
    Класс для работы с API hh.ru.

    Реализует запросы к внешнему API и преобразование
    полученных данных в объекты Vacancy.
    """

    _BASE_URL = "https://api.hh.ru/vacancies"

    def __init__(self, per_page: int = 20) -> None:
        """
        Конструктор клиента API.

        :param per_page: количество вакансий на одной странице ответа
        """
        self._per_page = per_page
        self._headers = {"User-Agent": "coursework-hh-api-bot"}

    def _request(self, params: dict[str, Any]) -> dict[str, Any]:
        """
        Приватный метод для отправки HTTP-запроса к API hh.ru.

        :param params: параметры запроса
        :return: JSON-ответ API в виде словаря
        """
        response = requests.get(
            self._BASE_URL,
            headers=self._headers,
            params=params,
            timeout=10,
        )
        response.raise_for_status()
        return response.json()

    def get_vacancies(self, keyword: str, pages: int = 1) -> List[Vacancy]:
        """
        Получить список вакансий по ключевому слову.

        :param keyword: поисковый запрос
        :param pages: количество страниц
        :return: список объектов Vacancy
        """
        all_vacancies: List[Vacancy] = []

        for page in range(pages):
            params = {
                "text": keyword,
                "page": page,
                "per_page": self._per_page,
            }

            data = self._request(params)
            items = data.get("items", [])

            for item in items:
                all_vacancies.append(Vacancy.from_hh_dict(item))

            total_pages = data.get("pages")
            if isinstance(total_pages, int) and page >= total_pages - 1:
                break

        return all_vacancies
