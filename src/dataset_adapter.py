import csv
import json
from pathlib import Path
from typing import Callable, Set


def normalize(x) -> str:
    return str(x).strip().lower()


def load_dataset(
    path: str,
    *,
    column: str | None = None,
    delimiter: str = ",",
    transform: Callable | None = None
) -> Set[str]:
    """
    Load ANY dataset into a canonical set[str].

    Supports:
      - .txt   (one identifier per line)
      - .csv   (select column)
      - .json  (list of values or objects)
    """
    path = Path(path)
    data: Set[str] = set()

    if path.suffix == ".txt":
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    data.add(normalize(line))

    elif path.suffix == ".csv":
        with open(path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f, delimiter=delimiter)
            for row in reader:
                value = transform(row) if transform else row[column]
                data.add(normalize(value))

    elif path.suffix == ".json":
        with open(path, encoding="utf-8") as f:
            obj = json.load(f)

        if not isinstance(obj, list):
            raise ValueError("JSON must be a list")

        for item in obj:
            value = transform(item) if transform else item
            data.add(normalize(value))

    else:
        raise ValueError(f"Unsupported dataset format: {path.suffix}")

    return data
