from job_search.hh_api import HHApi
from job_search.json_storage import JsonStorage
from job_search.api_client import ApiClient
from job_search.user_interface import user_interaction


def main() -> None:
    api = HHApi()
    storage = JsonStorage("data/vacancies.json")
    client = ApiClient(api=api, storage=storage)
    user_interaction(client)


if __name__ == "__main__":
    main()
