"""Перевірки на окремій базі atelier_test. Запуск: python -m pytest"""
import os

os.environ["DB_NAME"] = "atelier_test"

import pymysql
import pytest

import config
from app import app
from init_db import create_database
from queries import QUERIES, REPORTS
from tables import TABLES


@pytest.fixture(autouse=True, scope="session")
def database():
    assert config.DB["database"] == "atelier_test"
    create_database(config.DB, reset=True)


@pytest.fixture
def client():
    with app.test_client() as test_client:
        with test_client.session_transaction() as session:
            session["csrf"] = "t"
        yield test_client


@pytest.fixture
def sql():
    connection = pymysql.connect(**config.DB, charset="utf8mb4", autocommit=True)
    with connection.cursor() as cursor:
        def run(command, *params):
            cursor.execute(command, params)
            rows = cursor.fetchall()
            return rows[0][0] if rows and len(rows[0]) == 1 else rows or cursor.lastrowid
        yield run
    connection.close()


def post(client, url, **data):
    return client.post(url, data={"csrf": "t", **data}, follow_redirects=True)


def new_order(sql, *items):
    order = sql("INSERT INTO orders (customer_id, manager_id, due_date) VALUES (1, 1, CURDATE())")
    for service, quantity in items:
        sql("INSERT INTO order_items (order_id, service_id, quantity, unit_price) VALUES (%s, %s, %s, NULL)",
            order, service, quantity)
    return order


@pytest.mark.parametrize("name", TABLES)
def test_table_pages(client, sql, name):
    assert client.get(f"/tables/{name}/").status_code == 200
    assert client.get(f"/tables/{name}/new").status_code == 200
    for column in TABLES[name].columns:
        assert client.get(f"/tables/{name}/?q=а&sort={column}&dir=asc").status_code == 200
    row = sql(f"SELECT MIN(id) FROM {name}")
    assert client.get(f"/tables/{name}/{row}/edit").status_code == 200


def test_site_map_links_work(client):
    import re
    links = set(re.findall(r'href="(/[^"]*)"', client.get("/").text))
    assert len(links) >= 12 * 2 + 10 + 3
    for link in links:
        assert client.get(link).status_code == 200, link


def test_queries_and_reports(client):
    for number in range(1, len(QUERIES) + 1):
        page = client.get(f"/queries/{number}?date_from=2020-01-01")
        assert page.status_code == 200
        assert "записів немає" not in page.text, number
    for slug in REPORTS:
        page = client.get(f"/reports/{slug}?date_from=2020-01-01")
        assert page.status_code == 200 and "записів немає" not in page.text


def test_pagination(client):
    assert client.get("/tables/orders/").text.count("js-delete") == 10
    assert client.get("/tables/orders/?size=20").text.count("js-delete") == 20
    assert "Сторінка 2 із" in client.get("/tables/orders/?page=2").text


def test_delete_asks_for_confirmation(client):
    for page in ("/tables/orders/", "/orders/26"):
        assert "Ви дійсно бажаєте видалити рядок таблиці?" in client.get(page).text


def test_start_page_without_upcoming_shoots(client, sql):
    sql("UPDATE bookings SET status = 'cancelled' WHERE starts_at >= CURDATE()")
    assert "Останні зйомки" in client.get("/").text


def test_create_edit_delete(client, sql):
    page = post(client, "/tables/customers/new", full_name="Тест Тестович", phone="+380991112233", email="")
    assert page.request.path == "/tables/customers/" and "Тест Тестович" in page.text
    row = sql("SELECT id FROM customers WHERE phone = '+380991112233'")
    page = post(client, f"/tables/customers/{row}/edit", full_name="Нове Ім'я", phone="+380991112233")
    assert page.request.path == "/tables/customers/" and "Нове Ім&#39;я" in page.text
    assert "видалено" in post(client, f"/tables/customers/{row}/delete").text
    assert sql("SELECT COUNT(*) FROM customers WHERE id = %s", row) == 0


def test_bad_input_is_rejected(client):
    page = post(client, "/tables/customers/new", full_name="", phone="123")
    assert page.status_code == 422 and "Заповніть це поле" in page.text and "+380XXXXXXXXX" in page.text
    assert "уже існує" in post(client, "/tables/customers/new", full_name="А", phone="+380670000001").text
    assert client.post("/tables/customers/new", data={"full_name": "А"}).status_code == 400
    assert client.get("/tables/mysql.user/").status_code == 404
    assert client.get("/tables/orders/?sort=id;DROP&q='%25\\").status_code == 200


def test_linked_row_is_not_deleted(client, sql):
    assert "пов&#39;язані" in post(client, "/tables/customers/1/delete").text
    assert sql("SELECT COUNT(*) FROM customers WHERE id = 1") == 1


def test_photographer_and_hall_overlap(client, sql):
    order = new_order(sql, (2, 1))
    data = dict(order_id=order, photographer_id=2, hall_id=1, status="planned")
    assert "створено" in post(client, "/tables/bookings/new", **data, starts_at="2030-01-01T10:00", ends_at="2030-01-01T11:00").text
    busy = post(client, "/tables/bookings/new", **{**data, "hall_id": 2}, starts_at="2030-01-01T10:30", ends_at="2030-01-01T12:00")
    assert "Фотограф уже має зйомку" in busy.text
    busy = post(client, "/tables/bookings/new", **{**data, "photographer_id": 3}, starts_at="2030-01-01T10:30", ends_at="2030-01-01T12:00")
    assert "Зал уже зайнятий" in busy.text
    # Зйомка впритул одразу після попередньої дозволена.
    assert "створено" in post(client, "/tables/bookings/new", **data, starts_at="2030-01-01T11:00", ends_at="2030-01-01T12:00").text


def test_materials_are_written_off(client, sql):
    order = new_order(sql, (5, 10))
    before = sql("SELECT material_balance(1)")
    assert "У роботі" in post(client, f"/orders/{order}/status", status="in_work").text
    assert before - sql("SELECT material_balance(1)") == 10


def test_shortage_changes_nothing(client, sql):
    order = new_order(sql, (5, 100000))
    before = sql("SELECT material_balance(1)"), sql("SELECT material_balance(4)")
    assert "Недостатньо матеріалу" in post(client, f"/orders/{order}/status", status="in_work").text
    assert sql("SELECT status FROM orders WHERE id = %s", order) == "new"
    assert before == (sql("SELECT material_balance(1)"), sql("SELECT material_balance(4)"))


def test_debt_blocks_issue(client, sql):
    order = new_order(sql, (8, 1))
    for status in ("in_work", "ready"):
        post(client, f"/orders/{order}/status", status=status)
    assert "Борг: 80.00 грн" in post(client, f"/orders/{order}/status", status="issued").text
    sql("INSERT INTO payments (order_id, amount, kind, method) VALUES (%s, 80, 'final', 'card')", order)
    assert "Новий стан: Видане" in post(client, f"/orders/{order}/status", status="issued").text


def test_price_change_keeps_old_orders(client, sql):
    order = new_order(sql, (9, 1))
    sql("UPDATE services SET price = 999 WHERE id = 9")
    assert sql("SELECT order_debt(%s)", order) == 450


def test_items_are_locked_after_start(client, sql):
    order = new_order(sql, (8, 1))
    item = sql("SELECT id FROM order_items WHERE order_id = %s", order)
    post(client, f"/orders/{order}/status", status="in_work")
    assert "лише в новому замовленні" in post(client, f"/tables/order_items/{item}/delete").text


def test_cancel_frees_photographer(client, sql):
    order = new_order(sql, (2, 1))
    sql("INSERT INTO bookings (order_id, photographer_id, starts_at, ends_at) "
        "VALUES (%s, 4, '2031-01-01 10:00', '2031-01-01 11:00')", order)
    post(client, f"/orders/{order}/status", status="cancelled")
    assert sql("SELECT status FROM bookings WHERE order_id = %s", order) == "cancelled"
