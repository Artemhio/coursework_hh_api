from __future__ import annotations

from typing import Iterable, List

from job_search.api_client import ApiClient
from job_search.storage_base import AbstractVacancyStorage
from job_search.vacancy import Vacancy


def make_vacancy(
    vid: int,
    name: str,
    salary_from: int,
) -> Vacancy:
    """
    Вспомогательная функция для создания вакансии в тестах.
    """
    return Vacancy(
        id=str(vid),
        name=name,
        url=f"https://example.com/{vid}",
        salary_from=salary_from,
        salary_to=None,
        salary_currency="RUR",
        area_name="Moscow",
        employer_name="Test Company",
        requirement="Python и Django",
        responsibility="Разработка и поддержка",
    )


class DummyStorage(AbstractVacancyStorage):
    """
    Простое in-memory хранилище для тестирования ApiClient.
    """

    def __init__(self) -> None:
        self._vacancies: list[Vacancy] = []

    def add_vacancies(self, vacancies: Iterable[Vacancy]) -> None:
        """
        Добавляет вакансии во внутренний список без проверки дублей.
        """
        self._vacancies.extend(list(vacancies))

    def get_vacancies(self, **criteria) -> list[Vacancy]:
        """
        Возвращает все вакансии, критерии фильтрации в тестах не используются.
        """
        return list(self._vacancies)

    def delete_vacancy(self, vacancy: Vacancy) -> None:
        """
        Удаляет вакансию по URL из внутреннего списка.
        """
        self._vacancies = [
            v for v in self._vacancies
            if v.url != vacancy.url
        ]


class DummyApi:
    """
    Заглушка вместо реального HHApi для тестов.

    Всегда возвращает заранее подготовленный список вакансий.
    """

    def __init__(self, vacancies: List[Vacancy]) -> None:
        self._vacancies = vacancies
        self.calls: list[tuple[str, int]] = []

    def get_vacancies(self, keyword: str, pages: int = 1) -> List[Vacancy]:
        """
        Возвращает заранее подготовленные вакансии и запоминает параметры вызова.
        """
        self.calls.append((keyword, pages))
        return list(self._vacancies)


def test_search_and_save_uses_api_and_storage() -> None:
    """
    Проверяет, что ApiClient вызывает API и сохраняет данные в хранилище.
    """
    vacancies = [
        make_vacancy(1, "Dev junior", 100_000),
        make_vacancy(2, "Dev middle", 200_000),
    ]

    api = DummyApi(vacancies)
    storage = DummyStorage()
    client = ApiClient(api=api, storage=storage)

    result = client.search_and_save(keyword="Python", pages=2)

    # Проверяем, что вернулся тот же набор вакансий
    assert [v.id for v in result] == ["1", "2"]

    # Проверяем, что API был вызван с нужными параметрами
    assert api.calls == [("Python", 2)]

    # Проверяем, что вакансии были сохранены в хранилище
    stored = storage.get_vacancies()
    assert len(stored) == 2
    assert {v.id for v in stored} == {"1", "2"}


def test_filter_by_keyword_uses_internal_filtering() -> None:
    """
    Проверяет, что фильтрация по ключевому слову работает по полям
    name/requirement/responsibility.
    """
    v1 = make_vacancy(1, "Python Dev", 100_000)
    v2 = make_vacancy(2, "Java Dev", 200_000)
    v3 = make_vacancy(3, "Senior Python Engineer", 300_000)

    # Делаем так, чтобы только v1 и v3 содержали слово "python"
    v2.requirement = "Разработка на Java и Spring"
    v2.responsibility = "Поддержка Java-сервисов"

    storage = DummyStorage()
    storage.add_vacancies([v1, v2, v3])

    api = DummyApi([])
    client = ApiClient(api=api, storage=storage)

    result = client.filter_by_keyword("python")
    ids = {v.id for v in result}

    assert ids == {"1", "3"}


def test_top_by_salary_returns_sorted_vacancies() -> None:
    """
    Проверяет, что метод top_by_salary возвращает вакансии,
    отсортированные по убыванию зарплаты.
    """
    v1 = make_vacancy(1, "Dev junior", 100_000)
    v2 = make_vacancy(2, "Dev middle", 200_000)
    v3 = make_vacancy(3, "Dev senior", 300_000)

    storage = DummyStorage()
    storage.add_vacancies([v1, v2, v3])

    api = DummyApi([])
    client = ApiClient(api=api, storage=storage)

    top2 = client.top_by_salary(2)
    assert [v.id for v in top2] == ["3", "2"]
