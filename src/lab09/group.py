import csv
from pathlib import Path
from src.lab08.models import STUDENT_FIELDS, student_from_dict, validate_student


def ensure_storage(path: str | Path) -> None:
    db_path = Path(path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if not db_path.exists():
        with db_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=STUDENT_FIELDS)
            writer.writeheader()


def load_students(path: str | Path) -> list[dict]:
    ensure_storage(path)
    db_path = Path(path)

    result: list[dict] = []
    with db_path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or tuple(reader.fieldnames) != STUDENT_FIELDS:
            raise ValueError(f"Некорректный заголовок в CSV: {reader.fieldnames}")

        for row_num, raw in enumerate(reader, start=2):
            if None in raw or any(val is None for val in raw.values()):
                raise ValueError(f"Строка {row_num}: не совпадает число колонок")

            try:
                gpa_num = float(raw["gpa"].strip())
            except ValueError as err:
                raise ValueError(f"Строка {row_num}: некорректный балл {raw['gpa']!r}") from err

            prepared = {
                "fio": raw["fio"],
                "birthdate": raw["birthdate"],
                "group": raw["group"],
                "gpa": gpa_num,
            }
            try:
                result.append(student_from_dict(prepared))
            except ValueError as err:
                raise ValueError(f"Строка {row_num}: {err}") from err

    return result


def save_students(path: str | Path, students: list[dict]) -> None:
    for item in students:
        validate_student(item)

    db_path = Path(path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with db_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=STUDENT_FIELDS)
        writer.writeheader()
        writer.writerows(students)


def add_student(path: str | Path, student: dict) -> None:
    validate_student(student)
    items = load_students(path)
    items.append(
        {
            "fio": student["fio"].strip(),
            "birthdate": student["birthdate"],
            "group": student["group"].strip(),
            "gpa": float(student["gpa"]),
        }
    )
    save_students(path, items)


def list_students(path: str | Path, sort_by: str | None = None) -> list[dict]:
    if sort_by not in (None, "fio", "gpa"):
        raise ValueError(f"Недопустимый параметр сортировки: {sort_by!r}")

    items = load_students(path)
    if sort_by == "fio":
        return sorted(items, key=lambda rec: rec["fio"].lower())
    if sort_by == "gpa":
        return sorted(items, key=lambda rec: rec["gpa"], reverse=True)
    return items


def find_students(path: str | Path, substr: str) -> list[dict]:
    items = load_students(path)
    pattern = substr.strip().lower()
    return [rec for rec in items if pattern in rec["fio"].lower()]


def remove_student(path: str | Path, fio: str) -> int:
    items = load_students(path)
    target = fio.strip()
    filtered = [rec for rec in items if rec["fio"] != target]
    deleted = len(items) - len(filtered)
    if deleted > 0:
        save_students(path, filtered)
    return deleted


def update_student(path: str | Path, fio: str, **fields) -> bool:
    for field_name in fields:
        if field_name not in STUDENT_FIELDS:
            raise KeyError(f"Поле {field_name!r} отсутствует в модели студента")

    items = load_students(path)
    target = fio.strip()
    for pos, rec in enumerate(items):
        if rec["fio"] == target:
            copy_rec = dict(rec)
            copy_rec.update(fields)
            if type(copy_rec["fio"]) is str:
                copy_rec["fio"] = copy_rec["fio"].strip()
            if type(copy_rec["group"]) is str:
                copy_rec["group"] = copy_rec["group"].strip()
            if type(copy_rec["gpa"]) in (int, float):
                copy_rec["gpa"] = float(copy_rec["gpa"])
            validate_student(copy_rec)
            items[pos] = copy_rec
            save_students(path, items)
            return True
    return False
