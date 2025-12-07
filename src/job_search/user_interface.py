from __future__ import annotations

from .hh_api import HeadHunterAPI
from .json_storage import JSONStorage
from .utils import (
    cast_to_vacancies,
    filter_vacancies_by_keywords,
    filter_vacancies_by_salary_range,
    get_top_vacancies,
)


def user_interaction() -> None:
    """
    Консольный интерфейс взаимодействия с пользователем.

    Последовательность шагов:
    1. Запросить у пользователя параметры поиска.
    2. Получить вакансии с hh.ru.
    3. Сохранить их в JSON-файл.
    4. Отфильтровать по ключевым словам и диапазону зарплат.
    5. Показать топ N вакансий.
    """
    hh_api = HeadHunterAPI()
    storage = JSONStorage()

    search_query = input("Введите поисковый запрос: ").strip()
    if not search_query:
        print("Поисковый запрос не может быть пустым.")
        return

    top_n_str = input("Введите количество вакансий для вывода в топ N: ").strip()
    try:
        top_n = int(top_n_str)
    except ValueError:
        print("N должно быть числом.")
        return

    filter_words_str = input(
        "Введите ключевые слова для фильтрации вакансий (через пробел, можно пусто): "
    ).strip()
    filter_words = filter_words_str.split() if filter_words_str else []

    salary_range_str = input(
        "Введите диапазон зарплат (например, 100000-150000 или оставьте пустым): "
    ).strip()
    min_salary: int | None = None
    max_salary: int | None = None
    if salary_range_str:
        parts = salary_range_str.replace(" ", "").split("-")
        try:
            if len(parts) == 2:
                if parts[0]:
                    min_salary = int(parts[0])
                if parts[1]:
                    max_salary = int(parts[1])
        except ValueError:
            print("Диапазон зарплат введён некорректно, фильтр по зарплате не будет применён.")

    # 1. получаем сырые данные из API
    raw_vacancies = hh_api.get_vacancies(search_query)

    # 2. преобразуем их в объекты Vacancy
    vacancies = cast_to_vacancies(raw_vacancies)

    # 3. сохраняем в JSON-файл
    storage.add_vacancies(vacancies)

    # 4. фильтрация по ключевым словам
    if filter_words:
        vacancies = filter_vacancies_by_keywords(vacancies, filter_words)

    # 5. фильтрация по диапазону зарплат
    vacancies = filter_vacancies_by_salary_range(vacancies, min_salary, max_salary)

    # 6. выбираем топ N по зарплате
    vacancies = get_top_vacancies(vacancies, top_n)

    if not vacancies:
        print("Вакансии по заданным параметрам не найдены.")
        return

    # 7. вывод результатов в человекочитаемом виде
    for idx, vacancy in enumerate(vacancies, start=1):
        print(f"{idx}. {vacancy.title} — {vacancy.salary} руб.")
        if vacancy.employer:
            print(f"   Работодатель: {vacancy.employer}")
        print(f"   Ссылка: {vacancy.url}")
        print(f"   Описание: {vacancy.description[:200]}...")
        print()
