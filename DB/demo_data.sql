-- Навчальні дані. Усі люди й телефони вигадані.
-- Дати рахуються від поточного дня, тому запити й звіти завжди мають що показати.

USE atelier;

INSERT INTO customers (full_name, phone, email) VALUES
    ('Коваль Анна Сергіївна', '+380670000001', 'client1@example.com'),
    ('Мельник Богдан Ігорович', '+380670000002', 'client2@example.com'),
    ('Шевченко Олена Петрівна', '+380670000003', 'client3@example.com'),
    ('Бондар Максим Олегович', '+380670000004', 'client4@example.com'),
    ('Ткачук Ірина Василівна', '+380670000005', NULL),
    ('Поліщук Дмитро Андрійович', '+380670000006', 'client6@example.com'),
    ('Лисенко Софія Романівна', '+380670000007', 'client7@example.com'),
    ('Гончар Павло Юрійович', '+380670000008', 'client8@example.com'),
    ('Савчук Марія Іванівна', '+380670000009', 'client9@example.com'),
    ('Кравець Артем Миколайович', '+380670000010', NULL),
    ('Романюк Юлія Вікторівна', '+380670000011', 'client11@example.com'),
    ('Дяченко Назар Степанович', '+380670000012', 'client12@example.com'),
    ('Олійник Вікторія Денисівна', '+380670000013', 'client13@example.com'),
    ('Мороз Тарас Богданович', '+380670000014', 'client14@example.com');

INSERT INTO employees (full_name, phone, position, hired_at) VALUES
    ('Гнатюк Оксана Павлівна', '+380500000001', 'administrator', CURDATE() - INTERVAL 900 DAY),
    ('Руденко Ігор Васильович', '+380500000002', 'photographer', CURDATE() - INTERVAL 1200 DAY),
    ('Марчук Катерина Олексіївна', '+380500000003', 'photographer', CURDATE() - INTERVAL 640 DAY),
    ('Левченко Андрій Тарасович', '+380500000004', 'photographer', CURDATE() - INTERVAL 210 DAY),
    ('Захарчук Леся Миколаївна', '+380500000005', 'retoucher', CURDATE() - INTERVAL 500 DAY),
    ('Панасюк Роман Євгенович', '+380500000006', 'printer', CURDATE() - INTERVAL 380 DAY);

INSERT INTO halls (name) VALUES
    ('Білий зал'),
    ('Темний зал'),
    ('Зал для фото на документи');

INSERT INTO service_categories (name) VALUES
    ('Зйомка'),
    ('Друк'),
    ('Ретуш'),
    ('Рамки та альбоми');

INSERT INTO services (category_id, name, price, duration_min) VALUES
    (1, 'Фото на документи', 180.00, 15),
    (1, 'Портретна зйомка', 1500.00, 60),
    (1, 'Сімейна зйомка', 2400.00, 90),
    (1, 'Виїзна зйомка події', 4500.00, 180),
    (2, 'Друк 10×15', 12.00, NULL),
    (2, 'Друк 15×21', 25.00, NULL),
    (2, 'Друк А4', 60.00, NULL),
    (3, 'Базова ретуш фото', 80.00, NULL),
    (3, 'Реставрація старого фото', 450.00, NULL),
    (4, 'Рамка А4 зі встановленням', 320.00, NULL),
    (4, 'Фотоальбом на 20 сторінок', 1100.00, NULL),
    (4, 'Фотокнига преміум', 2900.00, NULL);

INSERT INTO materials (name, unit, min_stock) VALUES
    ('Фотопапір 10×15', 'sheet', 200),
    ('Фотопапір 15×21', 'sheet', 100),
    ('Фотопапір А4', 'sheet', 60),
    ('Чорнило для фотодруку', 'ml', 300),
    ('Рамка А4', 'piece', 10),
    ('Альбом на 20 сторінок', 'piece', 5);

INSERT INTO service_materials (service_id, material_id, qty_per_unit) VALUES
    (1, 1, 1),
    (1, 4, 0.4),
    (5, 1, 1),
    (5, 4, 0.4),
    (6, 2, 1),
    (6, 4, 0.8),
    (7, 3, 1),
    (7, 4, 1.6),
    (10, 5, 1),
    (10, 3, 1),
    (10, 4, 1.6),
    (11, 6, 1),
    (11, 1, 40),
    (11, 4, 16);

INSERT INTO stock_movements (material_id, kind, quantity, unit_cost, moved_at) VALUES
    (1, 'in', 600, 2.10, TIMESTAMP(CURDATE() - INTERVAL 75 DAY, '09:00:00')),
    (2, 'in', 250, 4.30, TIMESTAMP(CURDATE() - INTERVAL 75 DAY, '09:00:00')),
    (3, 'in', 70, 9.50, TIMESTAMP(CURDATE() - INTERVAL 75 DAY, '09:00:00')),
    (4, 'in', 900, 1.80, TIMESTAMP(CURDATE() - INTERVAL 75 DAY, '09:00:00')),
    (5, 'in', 14, 145.00, TIMESTAMP(CURDATE() - INTERVAL 75 DAY, '09:00:00')),
    (6, 'in', 9, 410.00, TIMESTAMP(CURDATE() - INTERVAL 75 DAY, '09:00:00')),
    (1, 'in', 200, 2.25, TIMESTAMP(CURDATE() - INTERVAL 20 DAY, '09:00:00')),
    (4, 'in', 200, 1.95, TIMESTAMP(CURDATE() - INTERVAL 20 DAY, '09:00:00')),
    (3, 'out', 4, 9.50, TIMESTAMP(CURDATE() - INTERVAL 12 DAY, '09:00:00'));

INSERT INTO orders (customer_id, manager_id, created_at, due_date) VALUES
    (1, 1, TIMESTAMP(CURDATE() - INTERVAL 60 DAY, '09:00:00'), CURDATE() - INTERVAL 55 DAY),
    (2, 1, TIMESTAMP(CURDATE() - INTERVAL 56 DAY, '10:13:00'), CURDATE() - INTERVAL 54 DAY),
    (3, 1, TIMESTAMP(CURDATE() - INTERVAL 52 DAY, '11:26:00'), CURDATE() - INTERVAL 45 DAY),
    (4, 1, TIMESTAMP(CURDATE() - INTERVAL 47 DAY, '12:39:00'), CURDATE() - INTERVAL 44 DAY),
    (5, 1, TIMESTAMP(CURDATE() - INTERVAL 43 DAY, '13:52:00'), CURDATE() - INTERVAL 38 DAY),
    (6, 1, TIMESTAMP(CURDATE() - INTERVAL 40 DAY, '14:05:00'), CURDATE() - INTERVAL 30 DAY),
    (1, 1, TIMESTAMP(CURDATE() - INTERVAL 36 DAY, '15:18:00'), CURDATE() - INTERVAL 33 DAY),
    (7, 1, TIMESTAMP(CURDATE() - INTERVAL 33 DAY, '16:31:00'), CURDATE() - INTERVAL 28 DAY),
    (8, 1, TIMESTAMP(CURDATE() - INTERVAL 29 DAY, '09:44:00'), CURDATE() - INTERVAL 27 DAY),
    (9, 1, TIMESTAMP(CURDATE() - INTERVAL 26 DAY, '10:57:00'), CURDATE() - INTERVAL 24 DAY),
    (10, 1, TIMESTAMP(CURDATE() - INTERVAL 23 DAY, '11:10:00'), CURDATE() - INTERVAL 15 DAY),
    (3, 1, TIMESTAMP(CURDATE() - INTERVAL 20 DAY, '12:23:00'), CURDATE() - INTERVAL 17 DAY),
    (11, 1, TIMESTAMP(CURDATE() - INTERVAL 17 DAY, '13:36:00'), CURDATE() - INTERVAL 10 DAY),
    (12, 1, TIMESTAMP(CURDATE() - INTERVAL 14 DAY, '14:49:00'), CURDATE() - INTERVAL 9 DAY),
    (1, 1, TIMESTAMP(CURDATE() - INTERVAL 12 DAY, '15:02:00'), CURDATE() - INTERVAL 6 DAY),
    (13, 1, TIMESTAMP(CURDATE() - INTERVAL 10 DAY, '16:15:00'), CURDATE() - INTERVAL 3 DAY),
    (2, 1, TIMESTAMP(CURDATE() - INTERVAL 8 DAY, '09:28:00'), CURDATE() - INTERVAL 1 DAY),
    (14, 1, TIMESTAMP(CURDATE() - INTERVAL 6 DAY, '10:41:00'), CURDATE() + INTERVAL 2 DAY),
    (5, 1, TIMESTAMP(CURDATE() - INTERVAL 5 DAY, '11:54:00'), CURDATE() + INTERVAL 3 DAY),
    (7, 1, TIMESTAMP(CURDATE() - INTERVAL 3 DAY, '12:07:00'), CURDATE() + INTERVAL 6 DAY),
    (6, 1, TIMESTAMP(CURDATE() - INTERVAL 2 DAY, '13:20:00'), CURDATE() + INTERVAL 7 DAY),
    (9, 1, TIMESTAMP(CURDATE() - INTERVAL 2 DAY, '14:33:00'), CURDATE() + INTERVAL 5 DAY),
    (10, 1, TIMESTAMP(CURDATE() - INTERVAL 1 DAY, '15:46:00'), CURDATE() + INTERVAL 8 DAY),
    (4, 1, TIMESTAMP(CURDATE() - INTERVAL 1 DAY, '16:59:00'), CURDATE() + INTERVAL 9 DAY),
    (12, 1, TIMESTAMP(CURDATE(), '09:12:00'), CURDATE() + INTERVAL 10 DAY),
    (13, 1, TIMESTAMP(CURDATE(), '10:25:00'), CURDATE() + INTERVAL 4 DAY);

-- Ціну не вказуємо: тригер order_items_before_insert бере її з прайсу.
INSERT INTO order_items (order_id, service_id, quantity, unit_price) VALUES
    (1, 2, 1, NULL),
    (1, 8, 5, NULL),
    (1, 5, 10, NULL),
    (2, 1, 1, NULL),
    (3, 3, 1, NULL),
    (3, 11, 1, NULL),
    (4, 5, 60, NULL),
    (5, 9, 1, NULL),
    (5, 7, 2, NULL),
    (5, 10, 1, NULL),
    (6, 4, 1, NULL),
    (6, 5, 80, NULL),
    (7, 6, 12, NULL),
    (8, 2, 1, NULL),
    (8, 10, 2, NULL),
    (9, 3, 1, NULL),
    (10, 1, 2, NULL),
    (11, 3, 1, NULL),
    (11, 8, 10, NULL),
    (11, 11, 1, NULL),
    (12, 5, 45, NULL),
    (12, 6, 10, NULL),
    (13, 2, 1, NULL),
    (13, 8, 8, NULL),
    (14, 7, 4, NULL),
    (14, 10, 2, NULL),
    (15, 3, 1, NULL),
    (15, 5, 30, NULL),
    (16, 9, 2, NULL),
    (16, 7, 2, NULL),
    (17, 4, 1, NULL),
    (17, 8, 20, NULL),
    (18, 1, 1, NULL),
    (18, 6, 4, NULL),
    (19, 2, 1, NULL),
    (19, 10, 1, NULL),
    (20, 5, 100, NULL),
    (20, 11, 1, NULL),
    (21, 3, 1, NULL),
    (21, 8, 6, NULL),
    (22, 2, 1, NULL),
    (23, 2, 1, NULL),
    (23, 5, 20, NULL),
    (24, 3, 1, NULL),
    (25, 4, 1, NULL),
    (26, 1, 1, NULL),
    (26, 7, 1, NULL);

INSERT INTO bookings (order_id, photographer_id, hall_id, starts_at, ends_at) VALUES
    (1, 2, 1, TIMESTAMP(CURDATE() - INTERVAL 58 DAY, '10:00:00'), TIMESTAMP(CURDATE() - INTERVAL 58 DAY, '11:00:00')),
    (2, 3, 3, TIMESTAMP(CURDATE() - INTERVAL 56 DAY, '12:00:00'), TIMESTAMP(CURDATE() - INTERVAL 56 DAY, '12:15:00')),
    (3, 2, 2, TIMESTAMP(CURDATE() - INTERVAL 50 DAY, '14:00:00'), TIMESTAMP(CURDATE() - INTERVAL 50 DAY, '15:30:00')),
    (6, 4, NULL, TIMESTAMP(CURDATE() - INTERVAL 37 DAY, '13:00:00'), TIMESTAMP(CURDATE() - INTERVAL 37 DAY, '16:00:00')),
    (8, 3, 1, TIMESTAMP(CURDATE() - INTERVAL 31 DAY, '11:00:00'), TIMESTAMP(CURDATE() - INTERVAL 31 DAY, '12:00:00')),
    (9, 2, 1, TIMESTAMP(CURDATE() - INTERVAL 26 DAY, '16:00:00'), TIMESTAMP(CURDATE() - INTERVAL 26 DAY, '17:30:00')),
    (10, 4, 3, TIMESTAMP(CURDATE() - INTERVAL 26 DAY, '10:00:00'), TIMESTAMP(CURDATE() - INTERVAL 26 DAY, '10:30:00')),
    (11, 3, 2, TIMESTAMP(CURDATE() - INTERVAL 20 DAY, '15:00:00'), TIMESTAMP(CURDATE() - INTERVAL 20 DAY, '16:30:00')),
    (13, 2, 1, TIMESTAMP(CURDATE() - INTERVAL 15 DAY, '10:00:00'), TIMESTAMP(CURDATE() - INTERVAL 15 DAY, '11:00:00')),
    (15, 4, 2, TIMESTAMP(CURDATE() - INTERVAL 10 DAY, '12:00:00'), TIMESTAMP(CURDATE() - INTERVAL 10 DAY, '13:30:00')),
    (17, 2, NULL, TIMESTAMP(CURDATE() - INTERVAL 6 DAY, '11:00:00'), TIMESTAMP(CURDATE() - INTERVAL 6 DAY, '14:00:00')),
    (18, 3, 3, TIMESTAMP(CURDATE() - INTERVAL 6 DAY, '13:00:00'), TIMESTAMP(CURDATE() - INTERVAL 6 DAY, '13:15:00')),
    (19, 4, 1, TIMESTAMP(CURDATE() - INTERVAL 3 DAY, '17:00:00'), TIMESTAMP(CURDATE() - INTERVAL 3 DAY, '18:00:00')),
    (21, 2, 1, TIMESTAMP(CURDATE(), '10:00:00'), TIMESTAMP(CURDATE(), '11:30:00')),
    (22, 3, 2, TIMESTAMP(CURDATE(), '12:00:00'), TIMESTAMP(CURDATE(), '13:00:00')),
    (23, 2, 1, TIMESTAMP(CURDATE(), '15:00:00'), TIMESTAMP(CURDATE(), '16:00:00')),
    (24, 4, 2, TIMESTAMP(CURDATE() + INTERVAL 1 DAY, '11:00:00'), TIMESTAMP(CURDATE() + INTERVAL 1 DAY, '12:30:00')),
    (25, 3, NULL, TIMESTAMP(CURDATE() + INTERVAL 3 DAY, '13:00:00'), TIMESTAMP(CURDATE() + INTERVAL 3 DAY, '16:00:00'));

INSERT INTO payments (order_id, amount, kind, method, paid_at) VALUES
    (1, 808.00, 'prepayment', 'card', TIMESTAMP(CURDATE() - INTERVAL 60 DAY, '17:30:00')),
    (1, 1212.00, 'final', 'card', TIMESTAMP(CURDATE() - INTERVAL 55 DAY, '12:00:00')),
    (2, 180.00, 'final', 'card', TIMESTAMP(CURDATE() - INTERVAL 56 DAY, '17:45:00')),
    (3, 1400.00, 'prepayment', 'cash', TIMESTAMP(CURDATE() - INTERVAL 52 DAY, '17:30:00')),
    (3, 2100.00, 'final', 'card', TIMESTAMP(CURDATE() - INTERVAL 45 DAY, '12:00:00')),
    (4, 288.00, 'prepayment', 'card', TIMESTAMP(CURDATE() - INTERVAL 47 DAY, '17:30:00')),
    (4, 432.00, 'final', 'card', TIMESTAMP(CURDATE() - INTERVAL 44 DAY, '12:00:00')),
    (5, 356.00, 'prepayment', 'card', TIMESTAMP(CURDATE() - INTERVAL 43 DAY, '17:30:00')),
    (5, 534.00, 'final', 'card', TIMESTAMP(CURDATE() - INTERVAL 38 DAY, '12:00:00')),
    (6, 2184.00, 'prepayment', 'cash', TIMESTAMP(CURDATE() - INTERVAL 40 DAY, '17:30:00')),
    (6, 3276.00, 'final', 'card', TIMESTAMP(CURDATE() - INTERVAL 30 DAY, '12:00:00')),
    (7, 300.00, 'final', 'card', TIMESTAMP(CURDATE() - INTERVAL 36 DAY, '17:45:00')),
    (8, 856.00, 'prepayment', 'card', TIMESTAMP(CURDATE() - INTERVAL 33 DAY, '17:30:00')),
    (8, 1284.00, 'final', 'card', TIMESTAMP(CURDATE() - INTERVAL 28 DAY, '12:00:00')),
    (10, 360.00, 'final', 'card', TIMESTAMP(CURDATE() - INTERVAL 26 DAY, '17:45:00')),
    (11, 1720.00, 'prepayment', 'card', TIMESTAMP(CURDATE() - INTERVAL 23 DAY, '17:30:00')),
    (11, 2580.00, 'final', 'card', TIMESTAMP(CURDATE() - INTERVAL 15 DAY, '12:00:00')),
    (12, 316.00, 'prepayment', 'cash', TIMESTAMP(CURDATE() - INTERVAL 20 DAY, '17:30:00')),
    (12, 474.00, 'final', 'card', TIMESTAMP(CURDATE() - INTERVAL 17 DAY, '12:00:00')),
    (13, 856.00, 'prepayment', 'card', TIMESTAMP(CURDATE() - INTERVAL 17 DAY, '17:30:00')),
    (13, 1284.00, 'final', 'card', TIMESTAMP(CURDATE() - INTERVAL 10 DAY, '12:00:00')),
    (14, 352.00, 'prepayment', 'card', TIMESTAMP(CURDATE() - INTERVAL 14 DAY, '17:30:00')),
    (14, 528.00, 'final', 'card', TIMESTAMP(CURDATE() - INTERVAL 9 DAY, '12:00:00')),
    (15, 1380.00, 'prepayment', 'cash', TIMESTAMP(CURDATE() - INTERVAL 12 DAY, '17:45:00')),
    (16, 408.00, 'prepayment', 'card', TIMESTAMP(CURDATE() - INTERVAL 10 DAY, '17:45:00')),
    (17, 3050.00, 'prepayment', 'card', TIMESTAMP(CURDATE() - INTERVAL 8 DAY, '17:45:00')),
    (18, 280.00, 'final', 'cash', TIMESTAMP(CURDATE() - INTERVAL 6 DAY, '17:45:00')),
    (19, 546.00, 'prepayment', 'card', TIMESTAMP(CURDATE() - INTERVAL 5 DAY, '17:45:00')),
    (20, 2300.00, 'final', 'card', TIMESTAMP(CURDATE() - INTERVAL 3 DAY, '17:45:00')),
    (21, 864.00, 'prepayment', 'cash', TIMESTAMP(CURDATE() - INTERVAL 2 DAY, '17:45:00')),
    (23, 870.00, 'prepayment', 'card', TIMESTAMP(CURDATE() - INTERVAL 1 DAY, '17:45:00')),
    (25, 900.00, 'prepayment', 'card', NOW());

-- Проводимо замовлення через стани: матеріали списують тригери.
UPDATE orders SET status = 'in_work' WHERE id IN (1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20);
UPDATE orders SET status = 'ready' WHERE id IN (1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 18);
UPDATE orders SET status = 'issued' WHERE id IN (1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14);
UPDATE orders SET status = 'cancelled' WHERE id IN (9);

UPDATE bookings SET status = 'done' WHERE status = 'planned' AND ends_at < CURDATE();

-- Списання датуємо днем замовлення, а не днем запуску цього скрипту.
UPDATE stock_movements AS m
JOIN order_items AS i ON i.id = m.order_item_id
JOIN orders AS o ON o.id = i.order_id
SET m.moved_at = o.created_at;
