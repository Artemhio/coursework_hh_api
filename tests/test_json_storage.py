from __future__ import annotations

from pathlib import Path

from job_search.json_storage import JsonStorage
from job_search.vacancy import Vacancy


def make_vacancy(
    vid: int,
    name: str,
    salary_from: int,
    area: str = "Moscow",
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
        area_name=area,
        employer_name="Test Company",
        requirement="Python и Django",
        responsibility="Разработка и поддержка",
    )


def test_add_and_load_vacancies(tmp_path: Path) -> None:
    """
    Проверяет, что вакансии сохраняются и загружаются из JSON без потерь.
    """
    path = tmp_path / "vacancies.json"
    storage = JsonStorage(path)

    v1 = make_vacancy(1, "Dev junior", 100_000)
    v2 = make_vacancy(2, "Dev middle", 200_000)

    storage.add_vacancies([v1, v2])
    loaded = storage.get_vacancies()

    assert len(loaded) == 2
    urls = {v.url for v in loaded}
    assert v1.url in urls
    assert v2.url in urls


def test_add_vacancies_avoids_duplicates(tmp_path: Path) -> None:
    """
    Проверяет, что дубликаты по URL не добавляются повторно.
    """
    path = tmp_path / "vacancies.json"
    storage = JsonStorage(path)

    v1 = make_vacancy(1, "Dev junior", 100_000)

    storage.add_vacancies([v1, v1])
    loaded = storage.get_vacancies()

    assert len(loaded) == 1
    assert loaded[0].url == v1.url


def test_get_vacancies_filters_by_area_keyword_and_min_salary(tmp_path: Path) -> None:
    """
    Проверяет фильтрацию по городу, ключевому слову и минимальной зарплате.
    """
    path = tmp_path / "vacancies.json"
    storage = JsonStorage(path)

    v1 = make_vacancy(1, "Python Dev", 100_000, area="Moscow")
    v2 = make_vacancy(2, "Java Dev", 150_000, area="Moscow")
    v3 = make_vacancy(3, "Django Dev", 250_000, area="SPB")

    storage.add_vacancies([v1, v2, v3])

    # Фильтр по городу (area/city)
    moscow_vacancies = storage.get_vacancies(area="Moscow")
    assert {v.id for v in moscow_vacancies} == {"1", "2"}

    # Фильтр по keyword (в названии/требованиях/обязанностях)
    python_vacancies = storage.get_vacancies(keyword="Django")
    ids = {v.id for v in python_vacancies}
    # В названии v3 есть Django, в требованиях у всех "Python и Django"
    assert "1" in ids
    assert "2" in ids
    assert "3" in ids

    # Фильтр по минимальной зарплате
    rich_vacancies = storage.get_vacancies(min_salary=200_000)
    rich_ids = {v.id for v in rich_vacancies}
    assert rich_ids == {"3"}


def test_delete_vacancy_removes_by_url(tmp_path: Path) -> None:
    """
    Проверяет удаление вакансии по URL.
    """
    path = tmp_path / "vacancies.json"
    storage = JsonStorage(path)

    v1 = make_vacancy(1, "Dev junior", 100_000)
    v2 = make_vacancy(2, "Dev middle", 200_000)

    storage.add_vacancies([v1, v2])

    storage.delete_vacancy(v1)
    loaded = storage.get_vacancies()

    urls = {v.url for v in loaded}
    assert v1.url not in urls
    assert v2.url in urls
