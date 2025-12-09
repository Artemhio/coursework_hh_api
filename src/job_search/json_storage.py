from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterable

from .storage_base import AbstractVacancyStorage
from .vacancy import Vacancy


class JsonStorage(AbstractVacancyStorage):
    """
    Хранилище вакансий в JSON-файле.

    Сохраняет список вакансий в файл в виде списка словарей.
    """

    def __init__(self, file_path: str | Path = "data/vacancies.json") -> None:
        """
        Создаёт экземпляр хранилища.

        :param file_path: путь к JSON-файлу с вакансиями.
        """
        self.__file_path = Path(file_path)

    @property
    def file_path(self) -> Path:
        """
        Возвращает путь к JSON-файлу с вакансиями.

        Свойство нужно для безопасного доступа к приватному атрибуту.
        """
        return self.__file_path

    def _load_raw(self) -> list[dict[str, Any]]:
        """
        Считывает данные из JSON-файла и возвращает список словарей.

        Если файл отсутствует или повреждён, возвращает пустой список.
        """
        if not self.__file_path.exists():
            return []

        try:
            with self.__file_path.open("r", encoding="utf-8") as f:
                data = json.load(f)
        except (json.JSONDecodeError, OSError):
            return []

        if not isinstance(data, list):
            return []

        # Оставляем только словари на случай мусора в файле
        return [item for item in data if isinstance(item, dict)]

    def _save_raw(self, data: list[dict[str, Any]]) -> None:
        """
        Сохраняет список словарей в JSON-файл.

        :param data: список словарей с данными вакансий.
        """
        self.__file_path.parent.mkdir(parents=True, exist_ok=True)
        with self.__file_path.open("w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def add_vacancies(self, vacancies: Iterable[Vacancy]) -> None:
        """
        Добавляет вакансии в файл, избегая дублей по полю URL.

        :param vacancies: итерируемый объект с экземплярами Vacancy.
        """
        raw = self._load_raw()
        existing_urls = {
            item.get("url")
            for item in raw
            if isinstance(item, dict) and item.get("url") is not None
        }

        changed = False
        for vacancy in vacancies:
            url = vacancy.url
            if not url or url in existing_urls:
                continue

            vacancy_dict = vacancy.to_dict()
            raw.append(vacancy_dict)
            existing_urls.add(url)
            changed = True

        if changed:
            self._save_raw(raw)

    def get_vacancies(self, **criteria: Any) -> list[Vacancy]:
        """
        Возвращает вакансии, отфильтрованные по критериям.

        Поддерживаемые критерии (минимальный набор):
        - area / city: город (строка, сравнение по равенству без учёта регистра);
        - keyword: ключевое слово в названии/описании без учёта регистра;
        - min_salary: минимальная зарплата (по полю salary_from).

        :param criteria: критерии фильтрации.
        :return: список подходящих вакансий.
        """
        raw = self._load_raw()
        vacancies: list[Vacancy] = []

        for item in raw:
            try:
                vacancies.append(Vacancy.from_dict(item))
            except TypeError:
                # Если структура словаря не совпала с __init__ Vacancy —
                # пропускаем запись.
                continue

        # area / city — синонимы, тесты используют area
        area = criteria.get("area") or criteria.get("city")
        keyword = criteria.get("keyword")
        min_salary = criteria.get("min_salary")

        if area:
            area_lower = str(area).lower()
            vacancies = [
                v
                for v in vacancies
                if (v.area_name or "").lower() == area_lower
            ]

        if keyword:
            kw_lower = str(keyword).lower()

            def _matches_keyword(v: Vacancy) -> bool:
                parts = [
                    (v.name or "").lower(),
                    (v.requirement or "").lower(),
                    (v.responsibility or "").lower(),
                ]
                return any(kw_lower in part for part in parts)

            vacancies = [v for v in vacancies if _matches_keyword(v)]

        if min_salary is not None:
            try:
                min_salary_val = int(min_salary)
            except (TypeError, ValueError):
                min_salary_val = None

            if min_salary_val is not None:
                vacancies = [
                    v
                    for v in vacancies
                    if v.salary_from is not None
                    and int(v.salary_from) >= min_salary_val
                ]

        return vacancies

    def delete_vacancy(self, vacancy: Vacancy) -> None:
        """
        Удаляет вакансию из хранилища по URL.

        Если вакансии с таким URL нет, метод просто ничего не делает.

        :param vacancy: экземпляр Vacancy, который нужно удалить.
        """
        raw = self._load_raw()
        url_to_delete = vacancy.url

        if not url_to_delete:
            return

        new_raw = [item for item in raw if item.get("url") != url_to_delete]

        if len(new_raw) != len(raw):
            self._save_raw(new_raw)
