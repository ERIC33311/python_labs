from datetime import date
from src.lab08.models import (
    format_student,
    make_student,
    student_age,
    student_from_dict,
    student_to_dict,
    update_student,
    validate_student,
)
from src.lab08.serialize import students_from_json, students_to_json


def main() -> None:
    print("=== 1. КОРРЕКТНЫЕ ЗАПИСИ ТУДА-ОБРАТНО ===")
    students = students_from_json("data/lab08/students_input.json")
    students_to_json(students, "data/lab08/students_output.json")
    for s in students:
        print(format_student(s))

    # Проверка граничного возраста (день рождения завтра -> ещё не исполнилось)
    s_edge = make_student("Тестов Тест Тестович", "2007-09-20", "БИВТ-26-6-1", 4.0)
    assert student_age(s_edge, today=date(2026, 9, 19)) == 18
    assert student_age(s_edge, today=date(2026, 9, 20)) == 19

    # Проверка копирования и иммутабельного update_student
    s_copy = student_to_dict(students[0])
    assert s_copy is not students[0]
    s_updated = update_student(students[0], gpa=4.9)
    assert students[0]["gpa"] == 4.3 and s_updated["gpa"] == 4.9

    print("\n=== 2. ЗАПИСЬ С НЕВЕРНОЙ ДАТОЙ (2003-02-30) ===")
    try:
        make_student("Ошибка Даты Дмитрий", "2003-02-30", "БИВТ-26-6-1", 4.0)
    except ValueError as e:
        print("ValueError:", e)

    print("\n=== 3. ЗАПИСЬ С GPA = 7 ===")
    try:
        make_student("Ошибка Балла Мария", "2007-01-15", "БИВТ-26-6-2", 7)
    except ValueError as e:
        print("ValueError:", e)

    print("\n=== 4. ДОПОЛНИТЕЛЬНЫЕ ПРОВЕРКИ (КЛЮЧИ, BOOL, БИТЫЙ JSON) ===")
    try:
        validate_student(
            {
                "fio": "Иванов И.И.",
                "birthdate": "2007-05-14",
                "group": "БИВТ-26-6-1",
                "gpa": True,
            }
        )
    except ValueError as e:
        print("bool как gpa -> ValueError:", e)

    try:
        student_from_dict({"fio": "Иванов И.И."})
    except ValueError as e:
        print("Нехватка ключей -> ValueError:", e)

    try:
        students_from_json("data/lab08/students_bad.json", policy="strict")
    except ValueError as e:
        print("students_bad.json (strict) -> ValueError:", e)

    print("\nВсе проверки успешно пройдены!")


if __name__ == "__main__":
    main()
