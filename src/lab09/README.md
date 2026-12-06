[<- Назад в главное меню](../../README.md)

# ЛР9. «База данных» на CSV: CRUD-функции над `students.csv` и CLI

## Задание A. Хранилище и CRUD-операции (`group.py`) ([код](../../src/lab09/group.py))

Реализовано файловое хранилище студентов в формате CSV поверх модели `Student` и валидации из ЛР8. Все функции принимают путь к файлу первым аргументом `path` и работают по схеме **«загрузить → изменить → сохранить»**.

### Реализованные функции и допущения:
* **`ensure_storage(path) -> None`**: создаёт недостающие родительские каталоги и инициализирует CSV-файл с одной строкой-заголовком `fio,birthdate,group,gpa`, если файл ещё не существует.
* **`load_students(path) -> list[dict]`**: читает CSV через `csv.DictReader`, проверяет точное соответствие заголовка `STUDENT_FIELDS` и количество колонок. На границе чтения преобразует строковое поле `gpa` во `float`, после чего прогоняет каждую запись через `student_from_dict`.
* **`save_students(path, students) -> None`**: валидирует все записи через `validate_student` и перезаписывает CSV целиком через `csv.DictWriter` (`newline=""`, `encoding="utf-8"`).
* **`add_student(path, student) -> None`**: проверяет запись через `validate_student`, загружает текущие записи, дописывает нового студента в конец и сохраняет файл.
* **`list_students(path, sort_by=None) -> list[dict]`**: возвращает список студентов без сортировки (`None`), по алфавиту (`"fio"`) или по убыванию среднего балла (`"gpa"`). При неизвестном `sort_by` выбрасывает `ValueError`.
* **`find_students(path, substr) -> list[dict]`**: выполняет регистронезависимый поиск по подстроке в поле `fio`.
* **`remove_student(path, fio) -> int`**: удаляет все записи с точным совпадением `fio` и возвращает количество удалённых строк.
* **`update_student(path, fio, **fields) -> bool`**: обновляет указанные поля первой найденной записи с заданным `fio`, валидирует результат и сохраняет файл. При неизвестном поле выбрасывает `KeyError`; возвращает `True`, если запись найдена, иначе `False`.

## Задание B. Консольная утилита (`cli_students.py`) ([код](../../src/lab09/cli_students.py))

Реализован CLI-интерфейс на базе `argparse` с общим параметром `--db` (по умолчанию `data/lab09/students.csv`) и пятью подкомандами (`add`, `list`, `find`, `remove`, `update`). Вывод записей выполняется через `format_student`, а любые ошибки валидации выводятся в `sys.stderr` с кодом возврата `1`.

## Демонстрация работы (сценарий запуска)

**Сценарий 1: Добавление записей и вывод списка (без сортировки и с `--sort gpa`)**
```bash
python -m src.lab09.cli_students add --fio "Иванов Иван Иванович" --birthdate 2007-05-14 --group "БИВТ-26-6-1" --gpa 4.3
python -m src.lab09.cli_students add --fio "Петрова Анна Сергеевна" --birthdate 2006-11-30 --group "БИВТ-26-6-2" --gpa 5.0
python -m src.lab09.cli_students add --fio "Сидоров Алексей Петрович" --birthdate 2007-09-20 --group "БИВТ-26-6-1" --gpa 3.75
python -m src.lab09.cli_students add --fio "Козлова Мария Дмитриевна" --birthdate 2007-02-10 --group "БИВТ-26-6-2" --gpa 4.85
python -m src.lab09.cli_students list
python -m src.lab09.cli_students list --sort gpa
```

![Добавление и вывод списка студентов](../../images/lab09/img01.png)

**Сценарий 2: Поиск, обновление, удаление и проверка ошибки валидации (`gpa = 7`)**
```bash
python -m src.lab09.cli_students find --q "иван"
python -m src.lab09.cli_students update --fio "Иванов Иван Иванович" --gpa 4.9 --group "БИВТ-26-6-2"
python -m src.lab09.cli_students remove --fio "Сидоров Алексей Петрович"
python -m src.lab09.cli_students list --sort fio
python -m src.lab09.cli_students add --fio "Ошибка Балла Олег" --birthdate 2007-01-15 --group "БИВТ-26-6-1" --gpa 7
```

![Поиск, обновление, удаление и ошибка валидации](../../images/lab09/img02.png)

### Итоговое содержимое [`data/lab09/students.csv`](../../data/lab09/students.csv)

```csv
fio,birthdate,group,gpa
Иванов Иван Иванович,2007-05-14,БИВТ-26-6-2,4.9
Петрова Анна Сергеевна,2006-11-30,БИВТ-26-6-2,5.0
Козлова Мария Дмитриевна,2007-02-10,БИВТ-26-6-2,4.85
```

## Выводы

В ходе лабораторной работы было реализовано файловое хранилище данных о студентах на базе формата CSV. Освоена работа с модулями pathlib и csv (DictReader, DictWriter), реализованы операции чтения, добавления, обновления и удаления записей с предварительной валидацией входных данных и приведением типов.
