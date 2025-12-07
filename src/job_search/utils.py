from __future__ import annotations

from typing import Iterable, Sequence

from .vacancy import Vacancy


def cast_to_vacancies(raw_items: Iterable[dict]) -> list[Vacancy]:
    """
    Преобразует «сырые» словари из API в список объектов Vacancy.
    """
    return [Vacancy.from_dict(item) for item in raw_items]


def filter_vacancies_by_keywords(
    vacancies: Iterable[Vacancy],
    keywords: Sequence[str],
) -> list[Vacancy]:
    """
    Фильтрует вакансии по ключевым словам.

    Вакансия попадает в результат, если хотя бы одно ключевое слово
    содержится в названии или описании (без учёта регистра).
    """
    words = [w.lower() for w in keywords]
    result: list[Vacancy] = []
    for vacancy in vacancies:
        text = (vacancy.title + " " + vacancy.description).lower()
        if any(w in text for w in words):
            result.append(vacancy)
    return result


def filter_vacancies_by_salary_range(
    vacancies: Iterable[Vacancy],
    min_salary: int | None,
    max_salary: int | None,
) -> list[Vacancy]:
    """
    Фильтрует вакансии по диапазону зарплат.

    Если min_salary задано — выбираются вакансии с зарплатой >= min_salary.
    Если max_salary задано — выбираются вакансии с зарплатой <= max_salary.
    """
    result: list[Vacancy] = []
    for vacancy in vacancies:
        if min_salary is not None and vacancy.salary < min_salary:
            continue
        if max_salary is not None and vacancy.salary > max_salary:
            continue
        result.append(vacancy)
    return result


def sort_vacancies_by_salary(
    vacancies: Iterable[Vacancy],
    reverse: bool = True,
) -> list[Vacancy]:
    """
    Возвращает список вакансий, отсортированных по зарплате.

    По умолчанию сортировка по убыванию (от большей зарплаты к меньшей).
    """
    return sorted(vacancies, reverse=reverse)


def get_top_vacancies(vacancies: Iterable[Vacancy], top_n: int) -> list[Vacancy]:
    """
    Возвращает топ N вакансий по зарплате.
    """
    sorted_vacancies = sort_vacancies_by_salary(vacancies)
    return sorted_vacancies[:top_n]
