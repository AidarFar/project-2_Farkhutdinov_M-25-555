import time
from prompt import string

def handle_db_errors(func):
    """Декоратор для обработки ошибок базы данных."""
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except FileNotFoundError:
            print("Ошибка: Файл данных не найден. Возможно, база данных не инициализирована.")
        except KeyError as e:
            print(f"Ошибка: Таблица или столбец {e} не найден.")
        except ValueError as e:
            print(f"Ошибка валидации: {e}")
        except Exception as e:
            print(f"Произошла непредвиденная ошибка: {e}")
    return wrapper

def confirm_action(action_name):
    """Декоратор с подтверждением опасных действий."""
    def decorator(func):
        def wrapper(*args, **kwargs):
            confirm = string(f'Вы уверены, что хотите выполнить "{action_name}"? [y/n]: ')
            if confirm.lower() == "y":
                return func(*args, **kwargs)
            print("Операция отменена.")
        return wrapper
    return decorator

def log_time(func):
    """Декоратор для замера времени выполнения функции."""
    def wrapper(*args, **kwargs):
        start = time.monotonic()
        result = func(*args, **kwargs)
        end = time.monotonic()
        print(f"Функция {func.__name__} выполнилась за {end - start:.3f} секунд.")
        return result
    return wrapper

def create_cacher():
    """Функция для кэширования результатов select."""
    cache = {}

    def cache_result(key, value_func):
        if key in cache:
            return cache[key]
        result = value_func()
        cache[key] = result
        return result

    return cache_result
