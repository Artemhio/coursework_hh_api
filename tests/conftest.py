"""
Общие настройки для тестов.

Добавляем папку `src` в sys.path, чтобы можно было импортировать пакет `job_search`.
"""

import sys
from pathlib import Path


# Корень проекта: .../coursework_hh_api
ROOT_DIR = Path(__file__).resolve().parents[1]

# Папка src: .../coursework_hh_api/src
SRC_DIR = ROOT_DIR / "src"

# Добавляем src в sys.path, если её там ещё нет
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))
