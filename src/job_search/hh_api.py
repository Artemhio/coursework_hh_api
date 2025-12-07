from __future__ import annotations

from typing import Any

import requests

from .api_client import APIClient


class HeadHunterAPI(APIClient):
    """Клиент для работы с API поиска вакансий HeadHunter (hh.ru)."""

    _BASE_URL: str = "https://api.hh.ru/vacancies"

    def __init__(self, per_page: int = 50, timeout: int = 10) -> None:
        """
        :param per_page: количество вакансий на одной странице результата
        :param timeout: максимальное время ожидания ответа от сервера в секундах
        """
        self._per_page = per_page
        self._timeout = timeout
        self._session = requests.Session()
        self._headers = {"User-Agent": "HH-User-Agent"}

    def _connect(self) -> None:
        """
        Выполняет пробный запрос к базовому URL и проверяет статус-код ответа.

        Если API недоступен, выбрасывает исключение ConnectionError.
        """
        response = self._session.get(
            self._BASE_URL,
            headers=self._headers,
            params={"per_page": 1},
            timeout=self._timeout,
        )
        if response.status_code != 200:
            raise ConnectionError(
                f"HeadHunter API is not available, status: {response.status_code}"
            )

    def get_vacancies(
        self,
        query: str,
        per_page: int | None = None,
        page: int = 0,
    ) -> list[dict[str, Any]]:
        """
        Запрашивает вакансии с hh.ru по ключевому слову.

        Сейчас для простоты получаем только одну страницу.
        При необходимости можно реализовать цикл по всем страницам.

        :param query: текст запроса для поиска вакансий
        :param per_page: количество вакансий на странице (если None — используется значение по умолчанию)
        :param page: номер страницы, начиная с 0
        :return: список словарей с данными вакансий из ответа API
        """
        self._connect()

        params = {
            "text": query,
            "per_page": per_page or self._per_page,
            "page": page,
        }

        response = self._session.get(
            self._BASE_URL,
            headers=self._headers,
            params=params,
            timeout=self._timeout,
        )
        response.raise_for_status()
        data = response.json()
        return data.get("items", [])
