from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class APIClient(ABC):
    """Abstract base class for working with vacancy APIs."""

    @abstractmethod
    def _connect(self) -> None:
        """Check that API is available and connection is OK."""
        raise NotImplementedError

    @abstractmethod
    def get_vacancies(
        self,
        query: str,
        per_page: int = 50,
        page: int = 0,
    ) -> list[dict[str, Any]]:
        """
        Get vacancies from API by search query.

        :param query: search text, e.g. 'Python'
        :param per_page: number of vacancies per page
        :param page: page number starting from 0
        :return: list of raw vacancy dicts from API
        """
        raise NotImplementedError
