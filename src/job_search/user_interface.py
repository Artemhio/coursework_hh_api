from __future__ import annotations

from typing import List

from .api_client import ApiClient
from .vacancy import Vacancy


def print_vacancies(vacancies: List[Vacancy]) -> None:
    """
    Печатает вакансии в человекочитаемом виде.

    :param vacancies: список объектов Vacancy.
    """
    if not vacancies:
        print("\n❗ Вакансий не найдено.")
        return

    print("\n==================== ВАКАНСИИ ====================")
    for v in vacancies:
        salary_text = ""
        if v.salary_from and v.salary_to:
            salary_text = f"{v.salary_from} — {v.salary_to} {v.salary_currency or ''}"
        elif v.salary_from:
            salary_text = f"от {v.salary_from} {v.salary_currency or ''}"
        elif v.salary_to:
            salary_text = f"до {v.salary_to} {v.salary_currency or ''}"
        else:
            salary_text = "не указана"

        print(
            f"""
Название: {v.name}
Компания: {v.employer_name}
Город: {v.area_name}
Зарплата: {salary_text}
URL: {v.url}
"""
        )
    print("=================================================\n")


def user_interaction(client: ApiClient) -> None:
    """
    Основная функция взаимодействия с пользователем.

    :param client: объект ApiClient, объединяющий API и хранилище.
    """
    print("\nДобро пожаловать в поиск вакансий HH!\n")

    keyword = input("Введите поисковый запрос (например: Python): ").strip()
    pages_raw = input("Сколько страниц загрузить? (по умолчанию 1): ").strip()

    try:
        pages = int(pages_raw) if pages_raw else 1
    except ValueError:
        pages = 1

    print("\n▶ Получаем вакансии с hh.ru...\n")
    found = client.search_and_save(keyword, pages)

    print(f"Найдено и сохранено вакансий: {len(found)}")

    # Фильтрация
    filter_kw = input(
        "\nВведите слово для фильтрации по описанию (или Enter): "
    ).strip()

    if filter_kw:
        filtered = client.filter_by_keyword(filter_kw)
        print(f"\nВакансий после фильтрации: {len(filtered)}")
        print_vacancies(filtered)
    else:
        filtered = client.load_from_storage()

    # TOP N
    top_raw = input(
        "\nСколько вакансий вывести в ТОП по зарплате? (например: 5): "
    ).strip()
    try:
        top_n = int(top_raw)
        top_list = client.top_by_salary(top_n)
        print("\nТОП вакансий по зарплате:")
        print_vacancies(top_list)
    except ValueError:
        print("\nТОП по зарплате пропущен.")

    print("\nРабота программы завершена.\n")
