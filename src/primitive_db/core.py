from decorators import handle_db_errors, confirm_action, log_time, create_cacher
from .utils import load_table_data, save_table_data
from prettytable import PrettyTable

VALID_TYPES = {"int": int, "str": str, "bool": bool}
cache_select = create_cacher()

@handle_db_errors
def create_table(metadata, table_name, columns):
    if table_name in metadata:
        print(f'Ошибка: Таблица "{table_name}" уже существует.')
        return metadata

    cols_dict = {"ID": "int"}
    for col in columns:
        if ":" not in col:
            raise ValueError(f"Некорректное значение: {col}")
        name, typ = col.split(":")
        if typ not in VALID_TYPES:
            raise ValueError(f"Некорректный тип: {typ}")
        cols_dict[name] = typ

    metadata[table_name] = cols_dict
    print(f'Таблица "{table_name}" успешно создана со столбцами: {", ".join(f"{k}:{v}" for k,v in cols_dict.items())}')
    return metadata

@handle_db_errors
@confirm_action("удаление таблицы")
def drop_table(metadata, table_name):
    if table_name not in metadata:
        print(f'Ошибка: Таблица "{table_name}" не существует.')
        return metadata
    del metadata[table_name]
    print(f'Таблица "{table_name}" успешно удалена.')
    return metadata

@handle_db_errors
def list_tables(metadata):
    if not metadata:
        print("Таблиц нет.")
    else:
        for table in metadata:
            print(f"- {table}")

# ---------------- CRUD ----------------

@handle_db_errors
@log_time
def insert(metadata, table_name, values):
    if table_name not in metadata:
        raise KeyError(table_name)
    table_data = load_table_data(table_name)
    cols = list(metadata[table_name].keys())[1:]  # исключаем ID
    if len(values) != len(cols):
        raise ValueError("Количество значений не соответствует количеству столбцов")
    new_id = max([r["ID"] for r in table_data], default=0) + 1
    record = {"ID": new_id}
    for i, col in enumerate(cols):
        typ = VALID_TYPES[metadata[table_name][col]]
        record[col] = typ(values[i])
    table_data.append(record)
    save_table_data(table_name, table_data)
    print(f'Запись с ID={new_id} успешно добавлена в таблицу "{table_name}".')

@handle_db_errors
@log_time
def select(metadata, table_name, where_clause=None):
    if table_name not in metadata:
        raise KeyError(table_name)
    table_data = load_table_data(table_name)

    def fetch_data():
        if where_clause is None:
            return table_data
        filtered = []
        for row in table_data:
            if all(row[k] == v for k, v in where_clause.items()):
                filtered.append(row)
        return filtered

    rows = cache_select(f"{table_name}_{where_clause}", fetch_data)

    if not rows:
        print("Записей не найдено.")
        return

    table = PrettyTable()
    table.field_names = list(metadata[table_name].keys())
    for row in rows:
        table.add_row([row[col] for col in table.field_names])
    print(table)

@handle_db_errors
@confirm_action("удаление записи")
def delete(metadata, table_name, where_clause):
    if table_name not in metadata:
        raise KeyError(table_name)
    table_data = load_table_data(table_name)
    new_data = [row for row in table_data if not all(row[k] == v for k, v in where_clause.items())]
    save_table_data(table_name, new_data)
    print(f"Удаление записей выполнено. Удалено: {len(table_data) - len(new_data)}")

@handle_db_errors
@log_time
def update(metadata, table_name, set_clause, where_clause):
    if table_name not in metadata:
        raise KeyError(table_name)
    table_data = load_table_data(table_name)
    updated_count = 0
    for row in table_data:
        if all(row[k] == v for k, v in where_clause.items()):
            for k, v in set_clause.items():
                typ = VALID_TYPES[metadata[table_name][k]]
                row[k] = typ(v)
            updated_count += 1
    save_table_data(table_name, table_data)
    print(f"Обновлено записей: {updated_count}")

@handle_db_errors
def info(metadata, table_name):
    if table_name not in metadata:
        raise KeyError(table_name)
    table_data = load_table_data(table_name)
    cols = ", ".join(f"{k}:{v}" for k, v in metadata[table_name].items())
    print(f"Таблица: {table_name}\nСтолбцы: {cols}\nКоличество записей: {len(table_data)}")
