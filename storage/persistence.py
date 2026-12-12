import json
from pathlib import Path

BASE_DIR: Path = Path(__file__).resolve().parent.parent
DATA_FILE: Path = BASE_DIR / "data" / "app_data.json"


def save_data(data: dict) -> None:
    """Simpan dictionary ke data/app_data.json."""
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


def load_data() -> dict:
    """Baca data/app_data.json. Return {} jika file belum ada atau rusak."""
    if not DATA_FILE.exists():
        return {}
    try:
        with DATA_FILE.open("r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return {}
