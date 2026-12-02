import csv
import json
from pathlib import Path

from .models import STUDENT_FIELDS, student_from_dict, student_to_dict


def students_to_json(students: list[dict], path: str | Path) -> None:
    data = [student_to_dict(s) for s in students]
    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    with file_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def students_from_json(path: str | Path, policy: str = "strict") -> list[dict]:
    if policy not in ("strict", "skip"):
        raise ValueError(f"policy: ожидалось 'strict' или 'skip', получено {policy!r}")

    file_path = Path(path)
    with file_path.open("r", encoding="utf-8") as f:
        raw_data = json.load(f)

    if not isinstance(raw_data, list):
        raise ValueError(
            f"JSON должен содержать массив объектов, получено {type(raw_data).__name__}"
        )

    valid_students: list[dict] = []
    skipped_errors: list[str] = []

    for idx, item in enumerate(raw_data, start=1):
        try:
            student = student_from_dict(item)
            valid_students.append(student)
        except ValueError as err:
            if policy == "strict":
                raise ValueError(f"Запись #{idx}: {err}") from err
            skipped_errors.append(f"  - Запись #{idx}: {err}")

    if policy == "skip" and skipped_errors:
        print(f"Пропущено битых записей: {len(skipped_errors)}")
        for msg in skipped_errors:
            print(msg)

    return valid_students


def students_from_csv(path: str | Path) -> list[dict]:
    file_path = Path(path)
    students: list[dict] = []

    with file_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != list(STUDENT_FIELDS):
            raise ValueError(
                f"Неверный заголовок CSV: ожидалось {list(STUDENT_FIELDS)}, получено {reader.fieldnames}"
            )

        for line_no, row in enumerate(reader, start=2):
            raw_gpa = row.get("gpa", "")
            try:
                gpa_val = float(raw_gpa.strip())
            except (ValueError, AttributeError) as err:
                raise ValueError(
                    f"Строка {line_no}: gpa: ожидалось число, получено {raw_gpa!r}"
                ) from err

            record_dict = {
                "fio": row["fio"],
                "birthdate": row["birthdate"],
                "group": row["group"],
                "gpa": gpa_val,
            }
            try:
                students.append(student_from_dict(record_dict))
            except ValueError as err:
                raise ValueError(f"Строка {line_no}: {err}") from err

    return students
