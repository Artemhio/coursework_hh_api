from job_search.vacancy import Vacancy


def test_vacancy_salary_comparison() -> None:
    low = Vacancy("Dev junior", "url1", 100, "desc")
    high = Vacancy("Dev senior", "url2", 200, "desc")
    assert high > low
