"""Вебсервіс фотоательє: Flask + MySQL."""
import math
import secrets
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation

import pymysql
from flask import Flask, abort, flash, redirect, render_template, request, session, url_for

import config
import db
from queries import NUMERIC, QUERIES, REPORT_BAR, REPORTS
from tables import GROUPS, ICONS, LABELS, MAIN_TABLE, TABLES

app = Flask(__name__)
app.secret_key = config.SECRET_KEY
if not app.secret_key or app.secret_key == "replace-with-generated-key":
    raise SystemExit("Задайте SECRET_KEY у файлі .env")
app.teardown_appcontext(db.close_db)

PAGE_SIZES = (10, 20)
NEXT_STATUS = {
    "new": [("in_work", "Взяти в роботу"), ("cancelled", "Скасувати")],
    "in_work": [("ready", "Позначити готовим")],
    "ready": [("issued", "Видати клієнту")],
}
ORDER_PARTS = ("order_items", "bookings", "payments")


# ---------------------------------------------------------------- Допоміжне


@app.before_request
def check_csrf():
    """Приймати лише ті форми, які відкрито на нашому сайті."""
    session.setdefault("csrf", secrets.token_hex(16))
    if request.method == "POST" and request.form.get("csrf") != session["csrf"]:
        abort(400, "Форма застаріла. Оновіть сторінку й спробуйте ще раз.")


@app.context_processor
def common_context():
    return {
        "tables": TABLES, "groups": GROUPS, "icons": ICONS,
        "csrf": session.get("csrf", ""), "today": date.today(),
    }


@app.template_filter("show")
def show(value, column=""):
    """Подати значення з бази у звичному для людини вигляді."""
    if value is None or value == "":
        return "—"
    if column in LABELS:
        return LABELS[column].get(value, value)
    if column == "is_active":
        return "так" if value else "ні"
    if isinstance(value, datetime):
        return value.strftime("%d.%m.%Y %H:%M")
    if isinstance(value, date):
        return value.strftime("%d.%m.%Y")
    if isinstance(value, Decimal):
        # Гроші завжди з копійками, решта чисел без зайвих нулів.
        if value.as_tuple().exponent == -2:
            text = f"{value:,.2f}"
        else:
            text = f"{value:,.3f}".rstrip("0").rstrip(".")
        return text.replace(",", "\u00a0").replace(".", ",")
    return value


def get_table(name):
    if name not in TABLES:
        abort(404)
    return TABLES[name]


def get_row(table, row_id):
    # Назву таблиці беремо лише з TABLES, тому підставити чужий SQL через адресу не можна.
    row = db.fetch_one(f"SELECT * FROM {table.name} WHERE id = %s", (row_id,))
    if row is None:
        abort(404)
    return row


def list_url(table_name, order_id=None):
    """Куди перейти після збереження: на перегляд таблиці або назад до замовлення."""
    if table_name in ORDER_PARTS and order_id and request.values.get("back") == "order":
        return url_for("order_detail", order_id=order_id)
    return url_for("table_list", name=table_name)


# ---------------------------------------------------------------- Форми


def form_options(table, current):
    """Варіанти для випадних списків. Поточне значення лишається, навіть якщо його вже вимкнено."""
    result = {}
    for item in table.fields:
        if item.type != "select":
            continue
        if item.choices:
            result[item.name] = list(item.choices.items())
        else:
            options = [(row["id"], row["label"]) for row in db.fetch_all(item.options_sql)]
            value = current.get(item.name)
            if value and str(value) not in {str(key) for key, _ in options}:
                options.append((value, f"поточне значення (ID {value})"))
            result[item.name] = options
    return result


def parse_form(table, form):
    """Перевірити введене й перетворити на значення для бази."""
    values, errors = {}, {}
    for item in table.fields:
        raw = form.get(item.name, "").strip()
        if item.type == "bool":
            values[item.name] = 1 if raw else 0
            continue
        if not raw:
            values[item.name] = None
            if item.required:
                errors[item.name] = "Заповніть це поле."
            continue
        try:
            if item.type == "number":
                value = int(raw)
                if value <= 0:
                    errors[item.name] = "Введіть ціле число, більше за нуль."
            elif item.type in ("money", "quantity"):
                value = Decimal(raw.replace(",", "."))
                if not value.is_finite() or value < 0:
                    errors[item.name] = "Введіть невід'ємне число."
            elif item.type == "date":
                value = date.fromisoformat(raw)
            elif item.type == "datetime":
                value = datetime.fromisoformat(raw)
            elif item.type == "select" and item.choices:
                value = raw
                if raw not in item.choices:
                    errors[item.name] = "Оберіть значення зі списку."
            elif item.type == "select":
                value = int(raw)
            else:
                value = raw
        except (ValueError, InvalidOperation):
            value = None
            errors[item.name] = "Перевірте формат значення."
        values[item.name] = value

    phone = values.get("phone")
    if phone and not (len(phone) == 13 and phone.startswith("+380") and phone[1:].isdecimal()):
        errors["phone"] = "Введіть телефон у форматі +380XXXXXXXXX."
    if values.get("starts_at") and values.get("ends_at") and values["ends_at"] <= values["starts_at"]:
        errors["ends_at"] = "Кінець має бути пізніше за початок."
    return values, errors


def initial_values(table):
    now = datetime.now().replace(second=0, microsecond=0)
    values = {item.name: now if item.default == "now" else item.default for item in table.fields}
    for item in table.fields:  # наприклад, ?order_id=5 зі сторінки замовлення
        if item.name in request.args:
            values[item.name] = request.args[item.name]
    return values


def save_form(table, row_id=None):
    """Спільна логіка створення (row_id немає) і редагування."""
    current = get_row(table, row_id) if row_id else initial_values(table)
    errors = {}
    if request.method == "POST":
        values, errors = parse_form(table, request.form)
        if not errors:
            names = list(values)
            try:
                if row_id:
                    assignments = ", ".join(f"{name} = %s" for name in names)
                    db.execute(
                        f"UPDATE {table.name} SET {assignments} WHERE id = %s",
                        [*values.values(), row_id],
                    )
                    flash("Зміни збережено.", "success")
                else:
                    marks = ", ".join(["%s"] * len(names))
                    row_id = db.execute(
                        f"INSERT INTO {table.name} ({', '.join(names)}) VALUES ({marks})",
                        list(values.values()),
                    )
                    flash(f"Запис створено, його ID: {row_id}.", "success")
                return redirect(list_url(table.name, values.get("order_id")))
            except pymysql.MySQLError as error:
                flash(db.error_message(error), "error")
        current = {**current, **request.form.to_dict()}
        for item in table.fields:
            if item.type == "bool":
                current[item.name] = values[item.name]
    return render_template(
        "form.html", table=table, row=current, row_id=row_id, errors=errors,
        options=form_options(table, current), back=request.values.get("back", ""),
        cancel_url=list_url(table.name, current.get("order_id")),
    ), (422 if request.method == "POST" else 200)


@app.template_filter("initials")
def initials(name):
    """Перші літери прізвища та імені для кружечка біля ПІБ."""
    return "".join(word[0] for word in str(name).split()[:2]).upper()


@app.template_filter("input_value")
def input_value(value, kind):
    """Значення у форматі, який розуміє поле HTML-форми."""
    if value is None:
        return ""
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%dT%H:%M")
    if isinstance(value, Decimal) and kind == "quantity":
        return f"{value.normalize():f}"
    return value


# ---------------------------------------------------------------- Сторінки


def studio_summary():
    """Стан справ для стартової сторінки: зйомки, замовлення, борги, склад."""
    states = {row["status"]: row["n"] for row in db.fetch_all(
        "SELECT status, COUNT(*) AS n FROM orders GROUP BY status")}
    alerts = db.fetch_one(
        """SELECT (SELECT COUNT(*) FROM orders
                   WHERE status IN ('new', 'in_work') AND due_date < CURDATE()) AS late,
                  (SELECT COUNT(*) FROM orders
                   WHERE status <> 'cancelled' AND order_debt(id) > 0) AS debts,
                  (SELECT COUNT(*) FROM materials
                   WHERE material_balance(id) < min_stock) AS low_stock"""
    )
    shoots = f"SELECT * FROM ({TABLES['bookings'].list_sql}) AS t WHERE t.booking_status <> 'cancelled'"
    upcoming = db.fetch_all(f"{shoots} AND t.starts_at >= CURDATE() ORDER BY t.starts_at LIMIT 3")
    recent = [] if upcoming else db.fetch_all(f"{shoots} ORDER BY t.starts_at DESC LIMIT 3")
    return {"states": states, "alerts": alerts, "upcoming": upcoming, "recent": recent}


@app.get("/")
def index():
    """Стартова сторінка: мапа сайту."""
    counts = db.fetch_one(
        "SELECT " + ", ".join(f"(SELECT COUNT(*) FROM {name}) AS {name}" for name in TABLES)
    )
    return render_template(
        "index.html", counts=counts, queries=QUERIES, reports=REPORTS, **studio_summary()
    )


@app.get("/tables/<name>/")
def table_list(name):
    """Перегляд таблиці по сторінках, пошук, фільтр і сортування."""
    table = get_table(name)
    size = request.args.get("size", type=int)
    size = size if size in PAGE_SIZES else PAGE_SIZES[0]
    search = request.args.get("q", "").strip()
    sort = request.args.get("sort", "id")
    sort = sort if sort in table.columns else "id"
    direction = "asc" if request.args.get("dir") == "asc" else "desc"

    conditions, params = [], []
    if search:
        conditions.append("(" + " OR ".join(f"t.{column} LIKE %s" for column in table.search) + ")")
        escaped = search.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        params += [f"%{escaped}%"] * len(table.search)
    chosen = request.args.get("filter", "")
    if table.filter and chosen in table.filter[2]:
        conditions.append(f"t.{table.filter[0]} = %s")
        params.append(chosen)
    else:
        chosen = ""
    source = f"FROM ({table.list_sql}) AS t"
    if conditions:
        source += " WHERE " + " AND ".join(conditions)

    total = db.fetch_one(f"SELECT COUNT(*) AS n {source}", params)["n"]
    pages = max(1, math.ceil(total / size))
    page = min(max(request.args.get("page", 1, type=int), 1), pages)
    rows = db.fetch_all(
        f"SELECT * {source} ORDER BY t.{sort} {direction}, t.id DESC LIMIT %s OFFSET %s",
        [*params, size, (page - 1) * size],
    )

    def page_url(**changes):
        args = {"size": size, "q": search, "filter": chosen, "sort": sort, "dir": direction, "page": page}
        args.update(changes)
        return url_for("table_list", name=name, **{k: v for k, v in args.items() if v})

    return render_template(
        "table_list.html", table=table, rows=rows, total=total, page=page, pages=pages, size=size,
        sizes=PAGE_SIZES, search=search, chosen=chosen, sort=sort, direction=direction, page_url=page_url,
    )


@app.route("/tables/<name>/new", methods=["GET", "POST"])
def row_create(name):
    return save_form(get_table(name))


@app.route("/tables/<name>/<int:row_id>/edit", methods=["GET", "POST"])
def row_edit(name, row_id):
    return save_form(get_table(name), row_id)


@app.post("/tables/<name>/<int:row_id>/delete")
def row_delete(name, row_id):
    table = get_table(name)
    row = get_row(table, row_id)
    try:
        db.execute(f"DELETE FROM {table.name} WHERE id = %s", (row_id,))
        flash(f"Запис {row_id} видалено.", "success")
    except pymysql.MySQLError as error:
        flash(db.error_message(error), "error")
    return redirect(list_url(name, row.get("order_id")))


@app.get("/orders/<int:order_id>")
def order_detail(order_id):
    """Замовлення цілком: позиції, зйомки, платежі, борг і кнопки зміни стану."""
    order = db.fetch_one(f"SELECT * FROM ({TABLES[MAIN_TABLE].list_sql}) AS t WHERE t.id = %s", (order_id,))
    if order is None:
        abort(404)
    parts = {
        name: db.fetch_all(f"SELECT * FROM ({TABLES[name].list_sql}) AS t WHERE t.order_id = %s ORDER BY t.id", (order_id,))
        for name in ORDER_PARTS
    }
    debt = db.fetch_one("SELECT order_debt(%s) AS debt", (order_id,))["debt"]
    return render_template(
        "order.html", order=order, parts=parts, debt=debt, actions=NEXT_STATUS.get(order["status"], []),
    )


@app.post("/orders/<int:order_id>/status")
def order_status(order_id):
    """Змінити стан. Правила перевіряють тригери бази: склад, борг, порядок станів."""
    get_row(TABLES[MAIN_TABLE], order_id)
    status = request.form.get("status")
    if status not in LABELS["status"]:
        abort(400)
    try:
        db.execute("UPDATE orders SET status = %s WHERE id = %s", (status, order_id))
        flash(f"Новий стан: {LABELS['status'][status]}.", "success")
    except pymysql.MySQLError as error:
        flash(db.error_message(error), "error")
    return redirect(url_for("order_detail", order_id=order_id))


def query_params(query):
    """Дати для запиту з адреси сторінки; без них останні 30 днів."""
    today = date.today()
    defaults = {"day": today, "date_from": today - timedelta(days=30), "date_to": today}
    result = {}
    for name in query.params:
        try:
            result[name] = date.fromisoformat(request.args.get(name, ""))
        except ValueError:
            result[name] = defaults[name]
    return result


@app.get("/queries/")
def query_list():
    return render_template("query_list.html", queries=QUERIES)


@app.get("/queries/<int:number>")
def query_detail(number):
    if not 1 <= number <= len(QUERIES):
        abort(404)
    query = QUERIES[number - 1]
    params = query_params(query)
    return render_template(
        "query.html", query=query, number=number, params=params, numeric=NUMERIC,
        rows=db.fetch_all(query.sql, params),
    )


@app.get("/reports/")
def report_list():
    return render_template("report_list.html", reports=REPORTS)


@app.get("/reports/<slug>")
def report_detail(slug):
    if slug not in REPORTS:
        abort(404)
    query = REPORTS[slug]
    params = query_params(query)
    rows = db.fetch_all(query.sql, params)
    bar = REPORT_BAR[slug]
    return render_template(
        "report.html", query=query, params=params, rows=rows, numeric=NUMERIC, bar=bar,
        largest=max((row[bar] for row in rows), default=0), total=sum((row[bar] for row in rows), Decimal(0)),
    )


@app.errorhandler(400)
@app.errorhandler(404)
def show_error(error):
    text = "Такої сторінки або запису немає." if error.code == 404 else error.description
    return render_template("error.html", code=error.code, text=text), error.code


@app.errorhandler(pymysql.err.OperationalError)
def show_db_error(error):
    text = f"База даних не відповідає: {error.args[-1]}. Перевірте, чи запущено MySQL і чи правильний .env."
    return render_template("error.html", code=503, text=text), 503


if __name__ == "__main__":
    app.run(debug=True)
