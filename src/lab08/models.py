from datetime import date

STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")


def make_student(fio: str, birthdate: str, group: str, gpa: float | int) -> dict:
    rec = {
        "fio": fio.strip() if type(fio) is str else fio,
        "birthdate": birthdate,
        "group": group.strip() if type(group) is str else group,
        "gpa": float(gpa) if type(gpa) in (int, float) else gpa,
    }
    validate_student(rec)
    return rec


def validate_student(rec: dict) -> None:
    if type(rec) is not dict:
        raise ValueError(f"rec: ожидался словарь, получено {type(rec).__name__}")

    if set(rec.keys()) != set(STUDENT_FIELDS):
        raise ValueError(
            f"rec: неверный набор ключей, ожидалось {STUDENT_FIELDS}, получено {tuple(rec.keys())}"
        )

    if type(rec["fio"]) is not str or not rec["fio"].strip():
        raise ValueError(f"fio: ожидалась непустая строка, получено {rec['fio']!r}")

    if type(rec["group"]) is not str or not rec["group"].strip():
        raise ValueError(f"group: ожидалась непустая строка, получено {rec['group']!r}")

    birthdate = rec["birthdate"]
    if type(birthdate) is not str or len(birthdate) != 10 or birthdate[4] != "-" or birthdate[7] != "-":
        raise ValueError(f"birthdate: ожидалась строка формата YYYY-MM-DD, получено {birthdate!r}")

    try:
        b = date.fromisoformat(birthdate)
    except ValueError as err:
        raise ValueError(f"birthdate: несуществующая дата {birthdate!r}") from err

    if b > date.today():
        raise ValueError(f"birthdate: дата не может быть в будущем, получено {birthdate!r}")

    gpa = rec["gpa"]
    if type(gpa) not in (int, float) or not (0 <= gpa <= 5):
        raise ValueError(f"gpa: ожидалось число от 0 до 5, получено {gpa!r}")


def student_age(rec: dict, today: date | None = None) -> int:
    validate_student(rec)
    b = date.fromisoformat(rec["birthdate"])
    ref_date = today if today is not None else date.today()
    years = ref_date.year - b.year
    if (ref_date.month, ref_date.day) < (b.month, b.day):
        years -= 1
    return years


def format_student(rec: dict) -> str:
    validate_student(rec)
    parts = rec["fio"].split()
    if len(parts) == 1:
        initials = parts[0]
    else:
        initials = f"{parts[0]} {''.join(part[0].upper() + '.' for part in parts[1:])}"
    age = student_age(rec)
    return f"{initials} ({rec['group']}), {age} лет, GPA {rec['gpa']:.2f}"


def student_to_dict(rec: dict) -> dict:
    validate_student(rec)
    return dict(rec)


def student_from_dict(d: dict) -> dict:
    if type(d) is not dict:
        raise ValueError(f"d: ожидался словарь, получено {type(d).__name__}")

    for key in STUDENT_FIELDS:
        if key not in d:
            raise ValueError(f"d: отсутствует обязательный ключ {key!r}")

    gpa = d["gpa"]
    if type(gpa) not in (int, float):
        raise ValueError(f"gpa: ожидалось число, получено {gpa!r}")

    return make_student(d["fio"], d["birthdate"], d["group"], float(gpa))


def update_student(rec: dict, **fields) -> dict:
    validate_student(rec)
    for key in fields:
        if key not in STUDENT_FIELDS:
            raise KeyError(f"Неизвестное поле: {key!r}")

    new_rec = dict(rec)
    new_rec.update(fields)
    if type(new_rec["gpa"]) in (int, float):
        new_rec["gpa"] = float(new_rec["gpa"])
    validate_student(new_rec)
    return new_rec
