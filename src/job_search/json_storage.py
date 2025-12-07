from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, Any

from .storage_base import AbstractVacancyStorage
from .vacancy import Vacancy


class JSONStorage(AbstractVacancyStorage):
    """
    Хранилище вакансий в виде JSON-файла.

    Данные сохраняются в виде списка словарей, каждый словарь соответствует одной вакансии.
    """

    def __init__(self, filename: str | Path = "data/vacancies.json") -> None:
        """
        :param filename: путь к файлу, где будут храниться вакансии
        """
        self._filename = Path(filename)
        self._filename.parent.mkdir(parents=True, exist_ok=True)

    def _read_raw(self) -> list[dict[str, Any]]:
        """
        Читает «сырые» данные из файла.

        :return: список словарей, если файл существует и корректен, иначе пустой список
        """
        if not self._filename.exists():
            return []
        with self._filename.open("r", encoding="utf-8") as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError:
                return []
        if not isinstance(data, list):
            return []
        return data

    def _write_raw(self, items: list[dict[str, Any]]) -> None:
        """
        Записывает список словарей в JSON-файл, перезаписывая его содержимое.
        """
        with self._filename.open("w", encoding="utf-8") as f:
            json.dump(items, f, ensure_ascii=False, indent=2)

    def add_vacancies(self, vacancies: Iterable[Vacancy]) -> None:
        """
        Добавляет вакансии в файл, избегая дублирования по URL.
        """
        existing = self._read_raw()
        existing_urls = {item.get("url") for item in existing}

        for vacancy in vacancies:
            if vacancy.url not in existing_urls:
                existing.append(vacancy.to_dict())
                existing_urls.add(vacancy.url)

        self._write_raw(existing)

    def get_vacancies(self, **criteria) -> list[Vacancy]:
        """
        Возвращает список объектов Vacancy, отфильтрованных по критериям.

        Поддерживаемый критерий:
            - keywords: список ключевых слов для поиска в названии и описании
        """
        items = self._read_raw()
        vacancies = [Vacancy.from_dict(item) for item in items]

        keywords: list[str] = criteria.get("keywords", [])
        if keywords:
            lowered = [w.lower() for w in keywords]
            vacancies = [
                v
                for v in vacancies
                if any(w in (v.title.lower() + " " + v.description.lower()) for w in lowered)
            ]

        return vacancies

    def delete_vacancy(self, vacancy: Vacancy) -> None:
        """
        Удаляет вакансию из файла по URL.

        :param vacancy: объект вакансии, которую нужно удалить
        """
        items = self._read_raw()
        filtered = [item for item in items if item.get("url") != vacancy.url]
        self._write_raw(filtered)
