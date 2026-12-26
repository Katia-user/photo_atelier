"""Десять запитів курсового проєкту. Параметри: {day}, {date_from}, {date_to}."""
from dataclasses import dataclass, field


@dataclass
class Query:
    title: str
    about: str
    sql: str
    columns: dict
    params: list = field(default_factory=list)


DAY = ["day"]
PERIOD = ["date_from", "date_to"]

QUERIES = [
    Query(
        "Розклад фотографів на день",
        "Хто, де й кого знімає. З'єднує п'ять таблиць; виїзні зйомки не губляться завдяки LEFT JOIN.",
        """SELECT e.full_name AS photographer, b.starts_at, b.ends_at,
       COALESCE(h.name, 'виїзна') AS hall, c.full_name AS customer, c.phone
FROM bookings AS b
JOIN employees AS e ON e.id = b.photographer_id
JOIN orders AS o ON o.id = b.order_id
JOIN customers AS c ON c.id = o.customer_id
LEFT JOIN halls AS h ON h.id = b.hall_id
WHERE DATE(b.starts_at) = %(day)s AND b.status <> 'cancelled'
ORDER BY e.full_name, b.starts_at""",
        {"photographer": "Фотограф", "starts_at": "Початок", "ends_at": "Кінець", "hall": "Зал",
         "customer": "Клієнт", "phone": "Телефон"},
        DAY,
    ),
    Query(
        "Вартість замовлень за категоріями послуг",
        "Скільки замовили в кожній категорії за період. Скасовані замовлення не враховано.",
        """SELECT sc.name AS category, COUNT(DISTINCT o.id) AS orders_count,
       SUM(i.quantity * i.unit_price) AS total
FROM order_items AS i
JOIN orders AS o ON o.id = i.order_id
JOIN services AS s ON s.id = i.service_id
JOIN service_categories AS sc ON sc.id = s.category_id
WHERE o.status <> 'cancelled'
  AND o.created_at >= %(date_from)s AND o.created_at < %(date_to)s + INTERVAL 1 DAY
GROUP BY sc.id, sc.name
ORDER BY total DESC""",
        {"category": "Категорія", "orders_count": "Замовлень", "total": "Сума, грн"},
        PERIOD,
    ),
    Query(
        "Замовлення з боргом",
        "Позиції та платежі підсумовано окремо. В одному JOIN позиції помножилися б на платежі.",
        """SELECT o.id AS order_id, c.full_name AS customer, c.phone, o.status,
       t.total, COALESCE(p.paid, 0) AS paid, t.total - COALESCE(p.paid, 0) AS debt
FROM orders AS o
JOIN customers AS c ON c.id = o.customer_id
JOIN (SELECT order_id, SUM(quantity * unit_price) AS total
      FROM order_items GROUP BY order_id) AS t ON t.order_id = o.id
LEFT JOIN (SELECT order_id, SUM(IF(kind = 'refund', -amount, amount)) AS paid
           FROM payments GROUP BY order_id) AS p ON p.order_id = o.id
WHERE o.status <> 'cancelled' AND t.total > COALESCE(p.paid, 0)
ORDER BY debt DESC""",
        {"order_id": "Замовлення", "customer": "Клієнт", "phone": "Телефон", "status": "Стан",
         "total": "Сума, грн", "paid": "Оплачено, грн", "debt": "Борг, грн"},
    ),
    Query(
        "Матеріали нижче мінімального залишку",
        "Що закінчується на складі. HAVING відбирає матеріали вже після підрахунку залишку.",
        """SELECT m.name AS material, m.unit, m.min_stock,
       COALESCE(SUM(IF(v.kind = 'in', v.quantity, -v.quantity)), 0) AS balance
FROM materials AS m
LEFT JOIN stock_movements AS v ON v.material_id = m.id
GROUP BY m.id, m.name, m.unit, m.min_stock
HAVING balance < m.min_stock
ORDER BY balance / m.min_stock""",
        {"material": "Матеріал", "unit": "Одиниця", "min_stock": "Мінімум", "balance": "Залишок"},
    ),
    Query(
        "П'ять найпопулярніших послуг",
        "За кількістю замовлень, у яких є послуга.",
        """SELECT s.name AS service, COUNT(*) AS orders_count, SUM(i.quantity) AS quantity,
       SUM(i.quantity * i.unit_price) AS total
FROM order_items AS i
JOIN orders AS o ON o.id = i.order_id
JOIN services AS s ON s.id = i.service_id
WHERE o.status <> 'cancelled'
GROUP BY s.id, s.name
ORDER BY orders_count DESC, total DESC
LIMIT 5""",
        {"service": "Послуга", "orders_count": "Замовлень", "quantity": "Кількість", "total": "Сума, грн"},
    ),
    Query(
        "Завантаженість залів",
        "Скільки зйомок і годин припало на кожен зал за період.",
        """SELECT h.name AS hall, COUNT(b.id) AS bookings_count,
       ROUND(COALESCE(SUM(TIMESTAMPDIFF(MINUTE, b.starts_at, b.ends_at)), 0) / 60, 1) AS hours
FROM halls AS h
LEFT JOIN bookings AS b ON b.hall_id = h.id AND b.status <> 'cancelled'
  AND b.starts_at >= %(date_from)s AND b.starts_at < %(date_to)s + INTERVAL 1 DAY
GROUP BY h.id, h.name
ORDER BY hours DESC""",
        {"hall": "Зал", "bookings_count": "Зйомок", "hours": "Годин"},
        PERIOD,
    ),
    Query(
        "Постійні клієнти та середній чек",
        "Клієнти, які замовляли двічі або частіше.",
        """SELECT c.full_name AS customer, c.phone, COUNT(*) AS orders_count,
       ROUND(AVG(t.total), 2) AS average_total
FROM customers AS c
JOIN orders AS o ON o.customer_id = c.id AND o.status <> 'cancelled'
JOIN (SELECT order_id, SUM(quantity * unit_price) AS total
      FROM order_items GROUP BY order_id) AS t ON t.order_id = o.id
GROUP BY c.id, c.full_name, c.phone
HAVING COUNT(*) >= 2
ORDER BY orders_count DESC, average_total DESC""",
        {"customer": "Клієнт", "phone": "Телефон", "orders_count": "Замовлень",
         "average_total": "Середній чек, грн"},
    ),
    Query(
        "Прострочені замовлення",
        "Термін минув, а замовлення ще не готове.",
        """SELECT o.id AS order_id, c.full_name AS customer, c.phone, o.status, o.due_date,
       DATEDIFF(CURDATE(), o.due_date) AS days_late
FROM orders AS o
JOIN customers AS c ON c.id = o.customer_id
WHERE o.status IN ('new', 'in_work') AND o.due_date < CURDATE()
ORDER BY days_late DESC""",
        {"order_id": "Замовлення", "customer": "Клієнт", "phone": "Телефон", "status": "Стан",
         "due_date": "Виконати до", "days_late": "Днів прострочення"},
    ),
    Query(
        "Вартість витрачених матеріалів за послугами",
        "Скільки коштували матеріали для кожної послуги за період.",
        """SELECT s.name AS service, COUNT(DISTINCT m.id) AS materials_count,
       ROUND(SUM(v.quantity * v.unit_cost), 2) AS cost
FROM stock_movements AS v
JOIN materials AS m ON m.id = v.material_id
JOIN order_items AS i ON i.id = v.order_item_id
JOIN services AS s ON s.id = i.service_id
WHERE v.kind = 'out'
  AND v.moved_at >= %(date_from)s AND v.moved_at < %(date_to)s + INTERVAL 1 DAY
GROUP BY s.id, s.name
ORDER BY cost DESC""",
        {"service": "Послуга", "materials_count": "Видів матеріалів", "cost": "Вартість, грн"},
        PERIOD,
    ),
    Query(
        "Послуги, які жодного разу не замовляли",
        "Кандидати на вилучення з прайсу або на рекламу.",
        """SELECT sc.name AS category, s.name AS service, s.price
FROM services AS s
JOIN service_categories AS sc ON sc.id = s.category_id
WHERE NOT EXISTS (SELECT 1 FROM order_items AS i WHERE i.service_id = s.id)
ORDER BY sc.name, s.name""",
        {"category": "Категорія", "service": "Послуга", "price": "Ціна, грн"},
    ),
]

NUMERIC = {
    "orders_count", "total", "paid", "debt", "min_stock", "balance", "quantity", "bookings_count",
    "hours", "average_total", "days_late", "materials_count", "cost", "price", "income", "refunds",
    "to_buy", "last_cost", "estimate",
}

REPORTS = {
    "revenue": Query(
        "Виручка за період",
        "Гроші, які надійшли від клієнтів, за днями. Повернення віднято.",
        """SELECT DATE(paid_at) AS day, COUNT(*) AS payments_count,
       SUM(IF(kind = 'refund', 0, amount)) AS income,
       SUM(IF(kind = 'refund', amount, 0)) AS refunds,
       SUM(IF(kind = 'refund', -amount, amount)) AS total
FROM payments
WHERE paid_at >= %(date_from)s AND paid_at < %(date_to)s + INTERVAL 1 DAY
GROUP BY DATE(paid_at)
ORDER BY day""",
        {"day": "День", "payments_count": "Платежів", "income": "Надійшло, грн",
         "refunds": "Повернено, грн", "total": "Разом, грн"},
        PERIOD,
    ),
    "purchase": Query(
        "Матеріали до закупівлі",
        "Матеріали, яких менше за мінімум. Радимо докупити до подвійного мінімального залишку.",
        """SELECT m.name AS material, m.unit, material_balance(m.id) AS balance, m.min_stock,
       2 * m.min_stock - material_balance(m.id) AS to_buy,
       ROUND((2 * m.min_stock - material_balance(m.id)) *
             COALESCE((SELECT v.unit_cost FROM stock_movements AS v
                       WHERE v.material_id = m.id AND v.kind = 'in'
                       ORDER BY v.moved_at DESC, v.id DESC LIMIT 1), 0), 2) AS estimate
FROM materials AS m
WHERE material_balance(m.id) < m.min_stock
ORDER BY m.name""",
        {"material": "Матеріал", "unit": "Одиниця", "balance": "Залишок", "min_stock": "Мінімум",
         "to_buy": "Докупити", "estimate": "Орієнтовно, грн"},
    ),
    "workload": Query(
        "Завантаженість фотографів",
        "Кількість зйомок і годин кожного фотографа за період.",
        """SELECT e.full_name AS photographer, COUNT(b.id) AS bookings_count,
       SUM(b.hall_id IS NULL AND b.id IS NOT NULL) AS outside_count,
       ROUND(COALESCE(SUM(TIMESTAMPDIFF(MINUTE, b.starts_at, b.ends_at)), 0) / 60, 1) AS hours
FROM employees AS e
LEFT JOIN bookings AS b ON b.photographer_id = e.id AND b.status <> 'cancelled'
  AND b.starts_at >= %(date_from)s AND b.starts_at < %(date_to)s + INTERVAL 1 DAY
WHERE e.position = 'photographer'
GROUP BY e.id, e.full_name
ORDER BY hours DESC""",
        {"photographer": "Фотограф", "bookings_count": "Зйомок", "outside_count": "З них виїзних",
         "hours": "Годин"},
        PERIOD,
    ),
}
# Колонка, за якою у звіті малюємо смужки та рахуємо підсумок.
REPORT_BAR = {"revenue": "total", "purchase": "estimate", "workload": "hours"}
NUMERIC |= {"payments_count", "outside_count"}
