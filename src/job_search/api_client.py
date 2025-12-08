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
    - сохранять вакансии в хранилище (JSON, БД и т.д.);
    - загружать вакансии из хранилища;
    - предоставлять удобные методы для работы с вакансиями.
    """

    def __init__(self, api: HHApi, storage: AbstractVacancyStorage) -> None:
        """
        Конструктор API-клиента.

        :param api: объект, реализующий взаимодействие с API hh.ru
        :param storage: объект хранилища вакансий
        """
        self.api = api
        self.storage = storage

    def search_and_save(self, keyword: str, pages: int = 1) -> List[Vacancy]:
        """
        Выполняет поиск вакансий на hh.ru и сохраняет их в хранилище.

        :param keyword: текст поискового запроса (например: "Python разработчик")
        :param pages: количество страниц API, которые нужно загрузить
        :return: список найденных вакансий (список объектов Vacancy)
        """
        vacancies = self.api.get_vacancies(keyword=keyword, pages=pages)
        self.storage.add_vacancies(vacancies)
        return vacancies

    def load_from_storage(self) -> List[Vacancy]:
        """
        Загружает список всех вакансий из хранилища.

        :return: список объектов Vacancy
        """
        return self.storage.get_vacancies()

    def filter_by_keyword(self, keyword: str) -> List[Vacancy]:
        """
        Фильтрует вакансии по ключевому слову в названии, требованиях или обязанностях.

        :param keyword: ключевое слово (например: "Django")
        :return: список подходящих вакансий
        """
        return self.storage.get_vacancies(keyword=keyword)

    def top_by_salary(self, n: int) -> List[Vacancy]:
        """
        Возвращает топ N вакансий с самой высокой зарплатой.

        :param n: количество вакансий в топе
        :return: список вакансий, отсортированных по убыванию зарплаты
        """
        vacancies = self.storage.get_vacancies()
        return sorted(vacancies, reverse=True)[:n]
