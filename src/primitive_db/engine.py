import shlex
from .core import create_table, drop_table, list_tables, insert, select, update, delete, info
from .utils import load_metadata, save_metadata

def print_help():
    print("\n***Процесс работы с таблицей***")
    print("Функции:")
    print("<command> create_table <имя_таблицы> <столбец1:тип> .. - создать таблицу")
    print("<command> list_tables - показать список всех таблиц")
    print("<command> drop_table <имя_таблицы> - удалить таблицу")
    print("<command> insert into <имя_таблицы> values (<значение1>, ...) - добавить запись")
    print("<command> select from <имя_таблицы> [where <столбец>=<значение>] - выбрать записи")
    print("<command> update <имя_таблицы> set <столбец>=<значение> where <столбец>=<значение> - обновить запись")
    print("<command> delete from <имя_таблицы> where <столбец>=<значение> - удалить запись")
    print("<command> info <имя_таблицы> - информация о таблице")
    print("\nОбщие команды:")
    print("<command> exit - выход из программы")
    print("<command> help - справочная информация\n")

def parse_condition(cond_str):
    key, val = cond_str.split("=")
    key = key.strip()
    val = val.strip().strip('"').strip("'")
    if val.lower() == "true":
        val = True
    elif val.lower() == "false":
        val = False
    else:
        try:
            val = int(val)
        except ValueError:
            pass
    return {key: val}

def parse_set_clause(set_str):
    return parse_condition(set_str)

def run():
    metadata = load_metadata()
    while True:
        user_input = input(">>> Введите команду: ").strip()
        if not user_input:
            continue
        args = shlex.split(user_input)
        cmd = args[0].lower()

        if cmd == "exit":
            save_metadata(metadata)
            break
        elif cmd == "help":
            print_help()
        elif cmd == "create_table":
            table_name = args[1]
            columns = args[2:]
            metadata = create_table(metadata, table_name, columns)
            save_metadata(metadata)
        elif cmd == "list_tables":
            list_tables(metadata)
        elif cmd == "drop_table":
            table_name = args[1]
            metadata = drop_table(metadata, table_name)
            save_metadata(metadata)
        elif cmd == "insert":
            if args[1].lower() != "into":
                print("Некорректная команда.")
                continue
            table_name = args[2]
            values_str = user_input.split("values")[1].strip().lstrip("(").rstrip(")")
            values = [v.strip().strip('"').strip("'") for v in values_str.split(",")]
            insert(metadata, table_name, values)
        elif cmd == "select":
            table_name = args[2]
            if "where" in args:
                idx = args.index("where")
                cond_str = " ".join(args[idx + 1:])
                where = parse_condition(cond_str)
                select(metadata, table_name, where)
            else:
                select(metadata, table_name)
        elif cmd == "update":
            table_name = args[1]
            set_idx = args.index("set")
            where_idx = args.index("where")
            set_clause = parse_set_clause(" ".join(args[set_idx + 1:where_idx]))
            where_clause = parse_condition(" ".join(args[where_idx + 1:]))
            update(metadata, table_name, set_clause, where_clause)
        elif cmd == "delete":
            table_name = args[2]
            where_idx = args.index("where")
            where_clause = parse_condition(" ".join(args[where_idx + 1:]))
            delete(metadata, table_name, where_clause)
        elif cmd == "info":
            table_name = args[1]
            info(metadata, table_name)
        else:
            print(f"Функции {cmd} нет. Попробуйте снова.")
