from __future__ import annotations

from typing import List

from .api_client import ApiClient
from .hh_api import HHApi
from .json_storage import JsonStorage
from .vacancy import Vacancy


def _print_vacancy(vacancy: Vacancy, index: int | None = None) -> None:
    """
    Печатает информацию об одной вакансии в удобном для чтения виде.

    :param vacancy: объект Vacancy, который нужно вывести.
    :param index: порядковый номер в списке (если есть).
    """
    prefix = f"{index}. " if index is not None else ""
    salary_parts: list[str] = []

    if vacancy.salary_from is not None:
        salary_parts.append(f"от {vacancy.salary_from}")
    if vacancy.salary_to is not None:
        salary_parts.append(f"до {vacancy.salary_to}")
    if vacancy.salary_currency:
        salary_parts.append(str(vacancy.salary_currency))

    salary_str = " ".join(salary_parts) if salary_parts else "не указана"

    print(f"{prefix}{vacancy.name}")
    print(f"   Компания: {vacancy.employer_name or 'не указано'}")
    print(f"   Город: {vacancy.area_name or 'не указано'}")
    print(f"   Зарплата: {salary_str}")
    print(f"   URL: {vacancy.url}")
    if vacancy.requirement:
        print(f"   Требования: {vacancy.requirement}")
    if vacancy.responsibility:
        print(f"   Обязанности: {vacancy.responsibility}")
    print("-" * 80)


def _input_int(prompt: str, default: int | None = None) -> int:
    """
    Запрашивает у пользователя целое число с обработкой ошибок.

    :param prompt: текст приглашения к вводу.
    :param default: значение по умолчанию, если пользователь ввёл пустую строку.
    :return: целое число, введённое пользователем или значение по умолчанию.
    """
    while True:
        raw = input(prompt).strip()
        if not raw and default is not None:
            return default
        try:
            return int(raw)
        except ValueError:
            print("Пожалуйста, введите целое число.")


def _print_menu() -> None:
    """
    Печатает главное меню программы.
    """
    print()
    print("==== Меню работы с вакансиями ====")
    print("1. Найти вакансии на hh.ru и сохранить в файл")
    print("2. Показать все сохранённые вакансии")
    print("3. Фильтр по ключевому слову")
    print("4. Топ N вакансий по зарплате")
    print("5. Удалить вакансию по URL")
    print("0. Выход")
    print("==================================")


def _delete_vacancy_by_url(api_client: ApiClient) -> None:
    """
    Удаляет вакансию из хранилища по URL.

    :param api_client: объект API-клиента, через который доступно хранилище.
    """
    url = input("Введите URL вакансии, которую нужно удалить: ").strip()
    if not url:
        print("URL не может быть пустым.")
        return

    vacancies = api_client.load_from_storage()
    target: Vacancy | None = None

    for vac in vacancies:
        if vac.url == url:
            target = vac
            break

    if target is None:
        print("Вакансия с таким URL не найдена.")
        return

    # Хранилище реализовано внутри storage, поэтому обращаемся к нему напрямую.
    api_client.storage.delete_vacancy(target)
    print("Вакансия удалена (если она была в хранилище).")


def user_interaction() -> None:
    """
    Основная функция взаимодействия с пользователем через консоль.

    Создаёт объекты API-клиента и хранилища, затем запускает цикл меню
    с возможностью искать, сохранять, фильтровать и просматривать вакансии.
    """
    # Настраиваем API и хранилище
    hh_api = HHApi(per_page=20)
    storage = JsonStorage("data/vacancies.json")
    api_client = ApiClient(api=hh_api, storage=storage)

    print("Добро пожаловать в программу поиска вакансий с hh.ru!")
    print("Данные будут сохраняться в файле: data/vacancies.json")

    while True:
        _print_menu()
        choice = input("Выберите пункт меню: ").strip()

        if choice == "0":
            print("Выход из программы. До свидания!")
            break

        elif choice == "1":
            keyword = input("Введите поисковый запрос (например: 'Python разработчик'): ").strip()
            if not keyword:
                print("Поисковый запрос не может быть пустым.")
                continue

            pages = _input_int("Сколько страниц API загрузить? (по умолчанию 1): ", default=1)
            print("Выполняю поиск, пожалуйста, подождите...")
            vacancies = api_client.search_and_save(keyword=keyword, pages=pages)
            print(f"Найдено и сохранено вакансий: {len(vacancies)}")

        elif choice == "2":
            vacancies = api_client.load_from_storage()
            if not vacancies:
                print("В хранилище пока нет вакансий.")
                continue

            print(f"Всего сохранённых вакансий: {len(vacancies)}")
            for idx, vac in enumerate(vacancies, start=1):
                _print_vacancy(vac, index=idx)

        elif choice == "3":
            keyword = input("Введите ключевое слово для фильтрации (по требованиям/обязанностям/названию): ").strip()
            if not keyword:
                print("Ключевое слово не может быть пустым.")
                continue

            filtered: List[Vacancy] = api_client.filter_by_keyword(keyword)
            if not filtered:
                print("По заданному ключевому слову вакансии не найдены.")
                continue

            print(f"Найдено вакансий: {len(filtered)}")
            for idx, vac in enumerate(filtered, start=1):
                _print_vacancy(vac, index=idx)

        elif choice == "4":
            n = _input_int("Сколько вакансий показать в ТОПе по зарплате? ", default=5)
            top_vacancies = api_client.top_by_salary(n)
            if not top_vacancies:
                print("В хранилище пока нет вакансий.")
                continue

            print(f"ТОП-{len(top_vacancies)} вакансий по зарплате:")
            for idx, vac in enumerate(top_vacancies, start=1):
                _print_vacancy(vac, index=idx)

        elif choice == "5":
            _delete_vacancy_by_url(api_client)

        else:
            print("Неизвестный пункт меню. Пожалуйста, выберите существующий вариант.")
