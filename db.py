"""З'єднання з MySQL: одне на кожен HTTP-запит."""
import pymysql
from flask import g

import config


def get_db():
    if "db" not in g:
        g.db = pymysql.connect(
            **config.DB, charset="utf8mb4", cursorclass=pymysql.cursors.DictCursor, autocommit=False
        )
    return g.db


def close_db(_error=None):
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


def fetch_all(sql, params=None):
    with get_db().cursor() as cursor:
        cursor.execute(sql, params)
        return cursor.fetchall()


def fetch_one(sql, params=None):
    with get_db().cursor() as cursor:
        cursor.execute(sql, params)
        return cursor.fetchone()


def execute(sql, params=None):
    """Змінити дані. Якщо база відхилила зміну, нічого не зберігається."""
    connection = get_db()
    try:
        with connection.cursor() as cursor:
            cursor.execute(sql, params)
            new_id = cursor.lastrowid
        connection.commit()
        return new_id
    except pymysql.MySQLError:
        connection.rollback()
        raise


def error_message(error):
    """Перекласти помилку MySQL на зрозумілий для працівника текст."""
    code, text = (error.args + ("",))[:2]
    if code == 1644:  # SIGNAL із наших тригерів: текст уже написано українською
        return text
    return {
        1062: "Такий запис уже існує: значення має бути унікальним.",
        1451: "Видалити не можна: із цим записом пов'язані інші дані.",
        1452: "Пов'язаного запису не існує.",
        3819: "Дані не відповідають обмеженням таблиці.",
        1264: "Число завелике для цього поля.",
        1406: "Текст задовгий для цього поля.",
    }.get(code, f"Помилка бази даних ({code}).")
