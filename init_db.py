"""Створює базу зі скриптів у папці DB.

python init_db.py           створити базу з навчальними даними
python init_db.py --empty   створити базу без даних
python init_db.py --reset   видалити наявну базу і створити заново
"""
import argparse
import sys

import pymysql

import config

DB_DIR = config.BASE_DIR / "DB"


def split_sql(text):
    """Поділити скрипт на команди з урахуванням DELIMITER."""
    delimiter, buffer, commands = ";", [], []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.upper().startswith("DELIMITER "):
            delimiter = stripped.split()[1]
            continue
        if not buffer and (not stripped or stripped.startswith("--")):
            continue
        buffer.append(line)
        if stripped.endswith(delimiter):
            commands.append("\n".join(buffer).rstrip()[: -len(delimiter)])
            buffer = []
    return commands


def run_file(cursor, name):
    for command in split_sql((DB_DIR / name).read_text(encoding="utf-8")):
        # Назву бази беремо з .env, тому ці дві команди скрипту пропускаємо.
        if command.startswith(("CREATE DATABASE", "USE ")):
            continue
        cursor.execute(command)


def create_database(settings, demo=True, reset=False):
    name = settings["database"]
    server = {key: value for key, value in settings.items() if key != "database"}
    connection = pymysql.connect(**server, charset="utf8mb4")
    try:
        with connection.cursor() as cursor:
            cursor.execute("SHOW DATABASES LIKE %s", (name,))
            if cursor.fetchone():
                if not reset:
                    raise SystemExit(
                        f"База {name} вже існує. Щоб створити її заново, "
                        "запустіть: python init_db.py --reset (усі дані буде видалено)."
                    )
                cursor.execute(f"DROP DATABASE `{name}`")
            cursor.execute(
                f"CREATE DATABASE `{name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
            cursor.execute(f"USE `{name}`")
            run_file(cursor, "create_db.sql")
            if demo:
                run_file(cursor, "demo_data.sql")
        connection.commit()
    finally:
        connection.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Створення бази даних фотоательє")
    parser.add_argument("--empty", action="store_true", help="без навчальних даних")
    parser.add_argument("--reset", action="store_true", help="видалити наявну базу")
    options = parser.parse_args()
    try:
        create_database(config.DB, demo=not options.empty, reset=options.reset)
    except pymysql.err.OperationalError as error:
        sys.exit(f"Помилка MySQL: {error.args[1]}\nПеревірте, чи запущено MySQL і чи правильний пароль у .env.")
    print(f"Готово: базу {config.DB['database']} створено.")
