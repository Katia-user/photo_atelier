"""Опис 12 таблиць для сторінок перегляду, створення й редагування.

Сторінки однакові для всіх таблиць, тому різниця між таблицями записана тут як дані:
list_sql   вибірка для сторінки перегляду
columns    колонки, які показуємо
search     колонки, у яких шукаємо
fields     поля форми
"""
from dataclasses import dataclass, field

LABELS = {
    "status": {
        "new": "Нове", "in_work": "У роботі", "ready": "Готове",
        "issued": "Видане", "cancelled": "Скасоване",
    },
    "booking_status": {"planned": "Заплановано", "done": "Проведено", "cancelled": "Скасовано"},
    "position": {
        "administrator": "Адміністратор", "photographer": "Фотограф",
        "retoucher": "Ретушер", "printer": "Оператор друку",
    },
    "unit": {"sheet": "арк.", "ml": "мл", "piece": "шт."},
    "kind": {"prepayment": "Передоплата", "final": "Доплата", "refund": "Повернення"},
    "method": {"cash": "Готівка", "card": "Картка"},
    "move_kind": {"in": "Надходження", "out": "Списання"},
}


@dataclass
class Field:
    name: str
    label: str
    type: str = "text"  # text, tel, email, number, money, quantity, date, datetime, bool, select
    required: bool = True
    choices: dict | None = None  # сталі варіанти
    options_sql: str | None = None  # варіанти з іншої таблиці: id, label
    help: str = ""
    default: object = None


@dataclass
class Table:
    name: str
    title: str
    one: str  # назва запису в знахідному відмінку: «Додати клієнта»
    group: str
    list_sql: str
    columns: dict
    search: list
    fields: list
    note: str = ""
    filter: tuple | None = None  # (колонка, підпис, варіанти)
    numeric: set = field(default_factory=set)


ORDERS_OPTIONS = """SELECT o.id, CONCAT('№', o.id, ', ', c.full_name) AS label
    FROM orders AS o JOIN customers AS c ON c.id = o.customer_id ORDER BY o.id DESC"""
NEW_ORDERS_OPTIONS = ORDERS_OPTIONS.replace("ORDER BY", "WHERE o.status = 'new' ORDER BY")

_all = [
    Table(
        "orders", "Замовлення", "замовлення", "Замовлення",
        """SELECT o.id, c.full_name AS customer, e.full_name AS manager, o.status, o.created_at,
                  o.due_date, o.note,
                  (SELECT COALESCE(SUM(i.quantity * i.unit_price), 0)
                   FROM order_items AS i WHERE i.order_id = o.id) AS total
           FROM orders AS o
           JOIN customers AS c ON c.id = o.customer_id
           JOIN employees AS e ON e.id = o.manager_id""",
        {"id": "№", "customer": "Клієнт", "manager": "Прийняв", "created_at": "Створено",
         "due_date": "Виконати до", "total": "Сума, грн", "status": "Стан"},
        ["customer", "note"],
        [
            Field("customer_id", "Клієнт", "select",
                  options_sql="SELECT id, CONCAT(full_name, ', ', phone) AS label FROM customers ORDER BY full_name"),
            Field("manager_id", "Прийняв замовлення", "select",
                  options_sql="SELECT id, full_name AS label FROM employees WHERE is_active ORDER BY position, full_name"),
            Field("due_date", "Виконати до", "date"),
            Field("note", "Примітка", required=False),
        ],
        note="Позиції, зйомки, платежі та зміна стану є на сторінці замовлення: натисніть його номер.",
        filter=("status", "Стан", LABELS["status"]),
        numeric={"total"},
    ),
    Table(
        "order_items", "Позиції замовлень", "позицію", "Замовлення",
        """SELECT i.id, i.order_id, c.full_name AS customer, s.name AS service, i.quantity, i.unit_price,
                  i.quantity * i.unit_price AS amount
           FROM order_items AS i
           JOIN orders AS o ON o.id = i.order_id
           JOIN customers AS c ON c.id = o.customer_id
           JOIN services AS s ON s.id = i.service_id""",
        {"id": "ID", "order_id": "Замовлення", "customer": "Клієнт", "service": "Послуга",
         "quantity": "Кількість", "unit_price": "Ціна, грн", "amount": "Сума, грн"},
        ["customer", "service"],
        [
            Field("order_id", "Замовлення", "select", options_sql=NEW_ORDERS_OPTIONS,
                  help="Позиції можна змінювати лише в новому замовленні."),
            Field("service_id", "Послуга", "select",
                  options_sql="SELECT id, CONCAT(name, ', ', price, ' грн') AS label FROM services WHERE is_active ORDER BY name"),
            Field("quantity", "Кількість", "number", default=1),
            Field("unit_price", "Ціна, грн", "money", required=False,
                  help="Залиште порожнім, щоб узяти поточну ціну з прайсу."),
        ],
        numeric={"quantity", "unit_price", "amount"},
    ),
    Table(
        "bookings", "Зйомки", "зйомку", "Замовлення",
        """SELECT b.id, b.order_id, c.full_name AS customer, e.full_name AS photographer,
                  COALESCE(h.name, 'виїзна') AS hall, b.starts_at, b.ends_at, b.status AS booking_status
           FROM bookings AS b
           JOIN orders AS o ON o.id = b.order_id
           JOIN customers AS c ON c.id = o.customer_id
           JOIN employees AS e ON e.id = b.photographer_id
           LEFT JOIN halls AS h ON h.id = b.hall_id""",
        {"id": "ID", "order_id": "Замовлення", "customer": "Клієнт", "photographer": "Фотограф",
         "hall": "Зал", "starts_at": "Початок", "ends_at": "Кінець", "booking_status": "Стан"},
        ["customer", "photographer", "hall"],
        [
            Field("order_id", "Замовлення", "select", options_sql=ORDERS_OPTIONS),
            Field("photographer_id", "Фотограф", "select",
                  options_sql="SELECT id, full_name AS label FROM employees WHERE position = 'photographer' AND is_active ORDER BY full_name"),
            Field("hall_id", "Зал", "select", required=False, help="Порожньо, якщо зйомка виїзна.",
                  options_sql="SELECT id, name AS label FROM halls WHERE is_active ORDER BY name"),
            Field("starts_at", "Початок", "datetime"),
            Field("ends_at", "Кінець", "datetime"),
            Field("status", "Стан", "select", choices=LABELS["booking_status"], default="planned"),
        ],
        filter=("booking_status", "Стан", LABELS["booking_status"]),
    ),
    Table(
        "payments", "Платежі", "платіж", "Замовлення",
        """SELECT p.id, p.order_id, c.full_name AS customer, p.amount, p.kind, p.method, p.paid_at
           FROM payments AS p
           JOIN orders AS o ON o.id = p.order_id
           JOIN customers AS c ON c.id = o.customer_id""",
        {"id": "ID", "order_id": "Замовлення", "customer": "Клієнт", "amount": "Сума, грн",
         "kind": "Вид", "method": "Спосіб", "paid_at": "Дата"},
        ["customer"],
        [
            Field("order_id", "Замовлення", "select", options_sql=ORDERS_OPTIONS),
            Field("amount", "Сума, грн", "money"),
            Field("kind", "Вид", "select", choices=LABELS["kind"], default="prepayment"),
            Field("method", "Спосіб", "select", choices=LABELS["method"], default="card"),
            Field("paid_at", "Дата й час", "datetime", default="now"),
        ],
        filter=("kind", "Вид", LABELS["kind"]),
        numeric={"amount"},
    ),
    Table(
        "customers", "Клієнти", "клієнта", "Люди",
        "SELECT id, full_name, phone, email, created_at FROM customers",
        {"id": "ID", "full_name": "ПІБ", "phone": "Телефон", "email": "Email", "created_at": "Додано"},
        ["full_name", "phone", "email"],
        [
            Field("full_name", "ПІБ"),
            Field("phone", "Телефон", "tel", help="Формат: +380XXXXXXXXX."),
            Field("email", "Email", "email", required=False),
        ],
    ),
    Table(
        "employees", "Працівники", "працівника", "Люди",
        "SELECT id, full_name, phone, position, hired_at, is_active FROM employees",
        {"id": "ID", "full_name": "ПІБ", "phone": "Телефон", "position": "Посада",
         "hired_at": "Прийнято", "is_active": "Працює"},
        ["full_name", "phone"],
        [
            Field("full_name", "ПІБ"),
            Field("phone", "Телефон", "tel", help="Формат: +380XXXXXXXXX."),
            Field("position", "Посада", "select", choices=LABELS["position"]),
            Field("hired_at", "Дата прийняття", "date"),
            Field("is_active", "Працює", "bool", default=1),
        ],
        filter=("position", "Посада", LABELS["position"]),
    ),
    Table(
        "services", "Послуги", "послугу", "Послуги",
        """SELECT s.id, c.name AS category, s.name, s.price, s.duration_min, s.is_active
           FROM services AS s JOIN service_categories AS c ON c.id = s.category_id""",
        {"id": "ID", "category": "Категорія", "name": "Назва", "price": "Ціна, грн",
         "duration_min": "Тривалість, хв", "is_active": "Надається"},
        ["name", "category"],
        [
            Field("category_id", "Категорія", "select",
                  options_sql="SELECT id, name AS label FROM service_categories ORDER BY name"),
            Field("name", "Назва"),
            Field("price", "Ціна, грн", "money"),
            Field("duration_min", "Тривалість, хв", "number", required=False, help="Лише для зйомок."),
            Field("is_active", "Надається", "bool", default=1),
        ],
        numeric={"price", "duration_min"},
    ),
    Table(
        "service_categories", "Категорії послуг", "категорію", "Послуги",
        """SELECT c.id, c.name, COUNT(s.id) AS services_count
           FROM service_categories AS c LEFT JOIN services AS s ON s.category_id = c.id
           GROUP BY c.id, c.name""",
        {"id": "ID", "name": "Назва", "services_count": "Послуг"},
        ["name"],
        [Field("name", "Назва")],
        numeric={"services_count"},
    ),
    Table(
        "halls", "Зали", "зал", "Послуги",
        "SELECT id, name, is_active FROM halls",
        {"id": "ID", "name": "Назва", "is_active": "Доступний"},
        ["name"],
        [Field("name", "Назва"), Field("is_active", "Доступний", "bool", default=1)],
    ),
    Table(
        "materials", "Матеріали", "матеріал", "Склад",
        "SELECT id, name, unit, min_stock, material_balance(id) AS balance FROM materials",
        {"id": "ID", "name": "Назва", "unit": "Одиниця", "balance": "Залишок",
         "min_stock": "Мінімум"},
        ["name"],
        [
            Field("name", "Назва"),
            Field("unit", "Одиниця", "select", choices=LABELS["unit"]),
            Field("min_stock", "Мінімальний залишок", "quantity", default=0),
        ],
        note="Залишок рахується з руху матеріалів, тому вручну його не вводять.",
        numeric={"balance", "min_stock"},
    ),
    Table(
        "service_materials", "Норми витрат", "норму", "Склад",
        """SELECT n.id, s.name AS service, m.name AS material, n.qty_per_unit, m.unit
           FROM service_materials AS n
           JOIN services AS s ON s.id = n.service_id
           JOIN materials AS m ON m.id = n.material_id""",
        {"id": "ID", "service": "Послуга", "material": "Матеріал", "qty_per_unit": "На одиницю послуги",
         "unit": "Одиниця"},
        ["service", "material"],
        [
            Field("service_id", "Послуга", "select",
                  options_sql="SELECT id, name AS label FROM services ORDER BY name"),
            Field("material_id", "Матеріал", "select",
                  options_sql="SELECT id, name AS label FROM materials ORDER BY name"),
            Field("qty_per_unit", "Витрата на одиницю послуги", "quantity"),
        ],
        numeric={"qty_per_unit"},
    ),
    Table(
        "stock_movements", "Рух матеріалів", "рух", "Склад",
        """SELECT v.id, m.name AS material, v.kind AS move_kind, v.quantity, m.unit, v.unit_cost,
                  i.order_id, v.moved_at
           FROM stock_movements AS v
           JOIN materials AS m ON m.id = v.material_id
           LEFT JOIN order_items AS i ON i.id = v.order_item_id""",
        {"id": "ID", "material": "Матеріал", "move_kind": "Вид", "quantity": "Кількість",
         "unit": "Одиниця", "unit_cost": "Ціна, грн", "order_id": "Замовлення", "moved_at": "Дата"},
        ["material"],
        [
            Field("material_id", "Матеріал", "select",
                  options_sql="SELECT id, name AS label FROM materials ORDER BY name"),
            Field("kind", "Вид", "select", choices=LABELS["move_kind"], default="in"),
            Field("quantity", "Кількість", "quantity"),
            Field("unit_cost", "Ціна за одиницю, грн", "money"),
            Field("moved_at", "Дата й час", "datetime", default="now"),
        ],
        note="Списання за замовленнями додає база, коли замовлення переходить у роботу.",
        filter=("move_kind", "Вид", LABELS["move_kind"]),
        numeric={"quantity", "unit_cost"},
    ),
]

TABLES = {table.name: table for table in _all}
MAIN_TABLE = "orders"
GROUPS = ["Замовлення", "Люди", "Послуги", "Склад"]
# Значки меню з файлу static/img/lucide.svg.
ICONS = {
    "orders": "clipboard-list", "order_items": "list-checks", "bookings": "camera", "payments": "wallet",
    "customers": "users", "employees": "id-card", "services": "tag", "service_categories": "layers",
    "halls": "door-open", "materials": "boxes", "service_materials": "ruler",
    "stock_movements": "arrow-left-right",
}
