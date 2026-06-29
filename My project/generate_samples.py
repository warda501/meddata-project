#!/usr/bin/env python3

from __future__ import annotations

import csv
from pathlib import Path
from random import uniform, randint
from typing import List

# CSV header
CSV_HEADER: List[str] = ["batch_id", "timestamp"] + [
    f"reading{i}" for i in range(1, 11)
]

DATA_FOLDER = Path(__file__).parent / "sample_data"


def _save_rows(path: Path, data_rows: List[List[str]]) -> None:
    """Save rows into a CSV file."""
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerows(data_rows)


def _create_reading() -> str:
    """Generate one random reading."""
    return f"{uniform(0, 9.999):.3f}"


def create_valid_file(file_path: Path, count: int = 10) -> None:
    """Create a valid CSV file."""

    data_rows: List[List[str]] = [CSV_HEADER]

    for _ in range(count):
        batch_no = str(randint(1, 999999))
        timestamp = "14:01:04"
        readings = [_create_reading() for _ in range(10)]

        data_rows.append([batch_no, timestamp] + readings)

    _save_rows(file_path, data_rows)


def make_zero_byte(file_path: Path) -> None:
    """Create an empty file."""
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.touch()


def create_duplicate_ids(file_path: Path) -> None:
    """Create a CSV with duplicate batch IDs."""

    data_rows: List[List[str]] = [CSV_HEADER]

    batch_no = "55"

    data_rows.append(
        [batch_no, "14:01:04"] + [_create_reading() for _ in range(10)]
    )

    data_rows.append(
        [batch_no, "14:01:05"] + [_create_reading() for _ in range(10)]
    )

    _save_rows(file_path, data_rows)


def create_invalid_name(directory: Path) -> Path:
    """Create a file with an incorrect name."""

    wrong_file = directory / "BADNAME_20230101.csv"
    create_valid_file(wrong_file, count=5)

    return wrong_file


if __name__ == "__main__":
    DATA_FOLDER.mkdir(exist_ok=True)

    create_valid_file(DATA_FOLDER / "MED_DATA_20230603140104.csv")
    make_zero_byte(DATA_FOLDER / "MED_DATA_20230603140105.csv")
    create_duplicate_ids(DATA_FOLDER / "MED_DATA_20230603140106.csv")

    create_invalid_name(DATA_FOLDER)

    print(f"Sample files created in: {DATA_FOLDER.resolve()}")