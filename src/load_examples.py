import json
from pathlib import Path


def load_examples() -> list[dict]:
    """Load example cases from the repository data file."""
    data_path = Path(__file__).resolve().parent.parent / "data" / "examples.json"

    with data_path.open("r", encoding="utf-8") as file:
        return json.load(file)
