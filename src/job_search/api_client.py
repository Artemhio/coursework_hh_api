from __future__ import annotations

from typing import List

from .hh_api import HHApi
from .storage_base import AbstractVacancyStorage
from .vacancy import Vacancy


class ApiClient:
    """
    Высокоуровневый клиент, объединяющий работу API hh.ru и системы хранения данных.

    Обязанности класса:
    - выполнять запросы к API (через HHApi);
    - сохранять вакансии в хранилище (JSON, CSV и т.д.);
    - загружать вакансии из хранилища;
    - обеспечивать единое рабочее API для верхнего уровня программы.
    """

    def __init__(self, api: HHApi, storage: AbstractVacancyStorage) -> None:
        """
        Конструктор API-клиента.

        :param api: объект, реализующий взаимодействие с API hh.ru
        :param storage: объект хранилища вакансий (JSON и т.д.)
        """
        self.api = api
        self.storage = storage

    def search_and_save(self, keyword: str, pages: int = 1) -> List[Vacancy]:
        """
        Выполняет поиск вакансий на hh.ru и сохраняет их в хранилище.

        :param keyword: поисковый запрос (например: "Python разработчик")
        :param pages: количество страниц API, которые нужно загрузить
        :return: список найденных вакансий
        """
        vacancies = self.api.get_vacancies(keyword=keyword, pages=pages)
        self.storage.add_vacancies(vacancies)
        return vacancies

    def load_from_storage(self) -> List[Vacancy]:
        """
        Загружает список вакансий из хранилища.

        :return: список объектов Vacancy
        """
        return self.storage.load_vacancies()

    def filter_by_keyword(self, keyword: str) -> List[Vacancy]:
        """
        Фильтрует вакансии по ключевому слову в:
        - названии вакансии
        - требованиях
        - обязанностях
        """
        keyword = keyword.lower()
        all_vacancies = self.storage.load_vacancies()

        result: list[Vacancy] = []
        for vac in all_vacancies:
            parts = [
                (vac.name or "").lower(),
                (vac.requirement or "").lower(),
                (vac.responsibility or "").lower(),
            ]
            if any(keyword in part for part in parts):
                result.append(vac)

        return result

    def top_by_salary(self, n: int) -> List[Vacancy]:
        """
        Возвращает топ N вакансий с самой высокой зарплатой.

        :param n: количество вакансий в топе
        """
        vacancies = self.storage.load_vacancies()
        return sorted(vacancies, reverse=True)[:n]
