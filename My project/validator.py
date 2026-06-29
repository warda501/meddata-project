#!/usr/bin/env python3

from __future__ import annotations

import csv
import re
from pathlib import Path
from typing import List, Optional

# CSV header (same as generate_samples.py)
CSV_HEADER: List[str] = ["batch_id", "timestamp"] + [
    f"reading{i}" for i in range(1, 11)
]

FILE_PATTERN = re.compile(r"^MED_DATA_(\d{14})\.csv$", re.IGNORECASE)
NUMBER_PATTERN = re.compile(r"^\d+(\.\d{1,3})?$")


def validate_name(name: str) -> Optional[str]:
    """Check whether the filename is valid."""

    if FILE_PATTERN.match(name):
        return None

    return f"Invalid filename: {name}"


def process_file(file_path: Path) -> List[str]:
    """Validate a CSV file."""

    errors: List[str] = []

    if not file_path.is_file():
        return [f"File not found: {file_path}"]

    if file_path.stat().st_size == 0:
        return ["Zero-byte file"]

    try:
        with file_path.open(newline="", encoding="utf-8") as file:
            reader = csv.reader(file)

            header = next(reader, None)

            if header is None:
                return ["Missing header row"]

            if header != CSV_HEADER:
                return [f"Invalid header: {header!r}"]

            batch_ids = set()

            for line_num, row in enumerate(reader, start=2):

                if len(row) != len(CSV_HEADER):
                    errors.append(
                        f"Line {line_num}: wrong column count ({len(row)})"
                    )
                    continue

                batch_id = row[0].strip()

                if batch_id in batch_ids:
                    errors.append(
                        f"Line {line_num}: duplicate batch_id '{batch_id}'"
                    )
                else:
                    batch_ids.add(batch_id)

                for index in range(2, 12):
                    value_text = row[index].strip()
                    column_name = CSV_HEADER[index]

                    try:
                        number = float(value_text)
                    except ValueError:
                        errors.append(
                            f"Line {line_num} {column_name}: not a number '{value_text}'"
                        )
                        continue

                    if number >= 10.0:
                        errors.append(
                            f"Line {line_num} {column_name}: value is {number}"
                        )

                    if not NUMBER_PATTERN.match(value_text):
                        errors.append(
                            f"Line {line_num} {column_name}: invalid format '{value_text}'"
                        )

    except csv.Error as error:
        errors.append(f"CSV error: {error}")

    except UnicodeDecodeError as error:
        errors.append(f"Encoding error: {error}")

    except Exception as error:
        errors.append(f"Unexpected error: {error}")

    return errors


if __name__ == "__main__":

    SAMPLE_FOLDER = Path(__file__).parent / "sample_data"

    for csv_file in SAMPLE_FOLDER.glob("*.csv"):

        print(f"\n--- {csv_file.name} ---")

        file_error = validate_name(csv_file.name)

        if file_error:
            print(f"NAME -> {file_error}")
        else:
            print("NAME -> OK")

        result = process_file(csv_file)

        for error in result:
            print(f" - {error}")

        if not result:
            print("VALID")