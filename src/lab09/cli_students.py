import argparse
import sys
from src.lab08.models import format_student, make_student
from src.lab09.group import (
    add_student,
    find_students,
    list_students,
    remove_student,
    update_student,
)


def cmd_add(args: argparse.Namespace) -> None:
    try:
        gpa_val = float(args.gpa)
    except ValueError as err:
        raise ValueError(f"gpa: ожидалось число, получено {args.gpa!r}") from err

    record = make_student(args.fio, args.birthdate, args.group, gpa_val)
    add_student(args.db, record)
    print(f"Добавлена запись: {format_student(record)}")


def cmd_list(args: argparse.Namespace) -> None:
    records = list_students(args.db, sort_by=args.sort)
    if not records:
        print("Хранилище пусто.")
        return
    for rec in records:
        print(format_student(rec))


def cmd_find(args: argparse.Namespace) -> None:
    matches = find_students(args.db, args.q)
    if not matches:
        print("Записи не найдены.")
        return
    for rec in matches:
        print(format_student(rec))


def cmd_remove(args: argparse.Namespace) -> None:
    count = remove_student(args.db, args.fio)
    print(f"Удалено записей: {count}")


def cmd_update(args: argparse.Namespace) -> None:
    changes = {}
    if args.birthdate is not None:
        changes["birthdate"] = args.birthdate
    if args.group is not None:
        changes["group"] = args.group
    if args.gpa is not None:
        try:
            changes["gpa"] = float(args.gpa)
        except ValueError as err:
            raise ValueError(f"gpa: ожидалось число, получено {args.gpa!r}") from err

    if not changes:
        raise ValueError("Укажите хотя бы один параметр для изменения (--birthdate, --group, --gpa)")

    if not update_student(args.db, args.fio, **changes):
        raise ValueError(f"Студент {args.fio!r} не найден в базе")
    print(f"Данные обновлены: {args.fio}")


HANDLERS = {
    "add": cmd_add,
    "list": cmd_list,
    "find": cmd_find,
    "remove": cmd_remove,
    "update": cmd_update,
}


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Утилита управления базой студентов (CSV)")
    parser.add_argument("--db", default="data/lab09/students.csv", help="Путь к CSV-файлу")

    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Добавить запись")
    p_add.add_argument("--db", default=argparse.SUPPRESS)
    p_add.add_argument("--fio", required=True)
    p_add.add_argument("--birthdate", required=True)
    p_add.add_argument("--group", required=True)
    p_add.add_argument("--gpa", required=True)

    p_list = sub.add_parser("list", help="Показать список")
    p_list.add_argument("--db", default=argparse.SUPPRESS)
    p_list.add_argument("--sort", choices=["fio", "gpa"], default=None)

    p_find = sub.add_parser("find", help="Поиск по ФИО")
    p_find.add_argument("--db", default=argparse.SUPPRESS)
    p_find.add_argument("--q", required=True)

    p_remove = sub.add_parser("remove", help="Удалить по ФИО")
    p_remove.add_argument("--db", default=argparse.SUPPRESS)
    p_remove.add_argument("--fio", required=True)

    p_update = sub.add_parser("update", help="Обновить поля записи")
    p_update.add_argument("--db", default=argparse.SUPPRESS)
    p_update.add_argument("--fio", required=True)
    p_update.add_argument("--birthdate", default=None)
    p_update.add_argument("--group", default=None)
    p_update.add_argument("--gpa", default=None)

    return parser


def main() -> None:
    parser = create_parser()
    args = parser.parse_args()
    try:
        HANDLERS[args.command](args)
    except (ValueError, KeyError, FileNotFoundError) as err:
        print(f"Ошибка: {err}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
