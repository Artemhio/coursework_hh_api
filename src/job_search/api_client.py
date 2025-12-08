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
    - сохранять вакансии в хранилище;
    - загружать вакансии из хранилища;
    - предоставлять удобные методы для фильтрации и сортировки вакансий.
    """

    def __init__(self, api: HHApi, storage: AbstractVacancyStorage) -> None:
        """
        Конструктор API-клиента.

        :param api: объект, реализующий взаимодействие с API hh.ru.
        :param storage: объект хранилища вакансий.
        """
        self.api = api
        self.storage = storage

    def search_and_save(self, keyword: str, pages: int = 1) -> List[Vacancy]:
        """
        Выполняет поиск вакансий на hh.ru и сохраняет их в хранилище.

        :param keyword: текст поискового запроса (например: "Python разработчик").
        :param pages: количество страниц API, которые нужно загрузить.
        :return: список найденных вакансий (список объектов Vacancy).
        """
        vacancies = self.api.get_vacancies(keyword=keyword, pages=pages)
        self.storage.add_vacancies(vacancies)
        return vacancies

    def load_from_storage(self) -> List[Vacancy]:
        """
        Загружает список всех вакансий из хранилища.

        :return: список объектов Vacancy.
        """
        return self.storage.get_vacancies()

    def filter_by_keyword(self, keyword: str) -> List[Vacancy]:
        """
        Фильтрует вакансии по ключевому слову в требованиях или обязанностях.

        :param keyword: ключевое слово (например: "Django").
        :return: список подходящих вакансий.
        """
        keyword = keyword.lower()
        all_vacancies = self.load_from_storage()

        return [
            vac
            for vac in all_vacancies
            if keyword in (vac.requirement or "").lower()
            or keyword in (vac.responsibility or "").lower()
            or keyword in (vac.name or "").lower()
        ]

    def top_by_salary(self, n: int) -> List[Vacancy]:
        """
        Возвращает топ N вакансий с самой высокой зарплатой.

        :param n: количество вакансий в топе.
        :return: список вакансий, отсортированных по убыванию зарплаты.
        """
        vacancies = self.load_from_storage()
        # Vacancy уже сравнивается по sort_index (см. dataclass(order=True))
        return sorted(vacancies, reverse=True)[:n]
