-- Створення бази даних фотоательє (MySQL 8).
-- Спосіб 1: python init_db.py
-- Спосіб 2: відкрити файл у MySQL Workbench або DBeaver і виконати весь скрипт.

CREATE DATABASE IF NOT EXISTS atelier
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE atelier;

-- ---------------------------------------------------------------- Довідники

CREATE TABLE customers (
    id          INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    full_name   VARCHAR(150) NOT NULL,
    phone       VARCHAR(13)  NOT NULL,
    email       VARCHAR(150) NULL,
    created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_customers_phone UNIQUE (phone),
    CONSTRAINT ck_customers_phone CHECK (phone REGEXP '^[+]380[0-9]{9}$')
) ENGINE = InnoDB;

CREATE TABLE employees (
    id         INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    full_name  VARCHAR(150) NOT NULL,
    phone      VARCHAR(13)  NOT NULL,
    position   VARCHAR(20)  NOT NULL,
    hired_at   DATE         NOT NULL,
    is_active  BOOLEAN      NOT NULL DEFAULT TRUE,
    CONSTRAINT uq_employees_phone UNIQUE (phone),
    CONSTRAINT ck_employees_phone CHECK (phone REGEXP '^[+]380[0-9]{9}$'),
    CONSTRAINT ck_employees_position
        CHECK (position IN ('administrator', 'photographer', 'retoucher', 'printer'))
) ENGINE = InnoDB;

CREATE TABLE halls (
    id         INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name       VARCHAR(100) NOT NULL,
    is_active  BOOLEAN      NOT NULL DEFAULT TRUE,
    CONSTRAINT uq_halls_name UNIQUE (name)
) ENGINE = InnoDB;

CREATE TABLE service_categories (
    id    INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name  VARCHAR(100) NOT NULL,
    CONSTRAINT uq_service_categories_name UNIQUE (name)
) ENGINE = InnoDB;

CREATE TABLE services (
    id            INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    category_id   INT UNSIGNED   NOT NULL,
    name          VARCHAR(150)   NOT NULL,
    price         DECIMAL(10, 2) NOT NULL,
    duration_min  INT UNSIGNED   NULL,
    is_active     BOOLEAN        NOT NULL DEFAULT TRUE,
    CONSTRAINT uq_services_name UNIQUE (name),
    CONSTRAINT ck_services_price CHECK (price > 0),
    CONSTRAINT fk_services_category FOREIGN KEY (category_id) REFERENCES service_categories (id)
) ENGINE = InnoDB;

CREATE TABLE materials (
    id         INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name       VARCHAR(150)   NOT NULL,
    unit       VARCHAR(10)    NOT NULL,
    min_stock  DECIMAL(12, 3) NOT NULL,
    CONSTRAINT uq_materials_name UNIQUE (name),
    CONSTRAINT ck_materials_unit CHECK (unit IN ('sheet', 'ml', 'piece')),
    CONSTRAINT ck_materials_min_stock CHECK (min_stock >= 0)
) ENGINE = InnoDB;

-- Норми витрат: зв'язок «багато до багатьох» між послугами та матеріалами.
CREATE TABLE service_materials (
    id            INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    service_id    INT UNSIGNED   NOT NULL,
    material_id   INT UNSIGNED   NOT NULL,
    qty_per_unit  DECIMAL(10, 3) NOT NULL,
    CONSTRAINT uq_service_materials UNIQUE (service_id, material_id),
    CONSTRAINT ck_service_materials_qty CHECK (qty_per_unit > 0),
    CONSTRAINT fk_norms_service FOREIGN KEY (service_id) REFERENCES services (id) ON DELETE CASCADE,
    CONSTRAINT fk_norms_material FOREIGN KEY (material_id) REFERENCES materials (id)
) ENGINE = InnoDB;

-- ---------------------------------------------------------------- Замовлення

CREATE TABLE orders (
    id           INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    customer_id  INT UNSIGNED NOT NULL,
    manager_id   INT UNSIGNED NOT NULL,
    status       VARCHAR(20)  NOT NULL DEFAULT 'new',
    created_at   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    due_date     DATE         NOT NULL,
    note         VARCHAR(255) NULL,
    CONSTRAINT ck_orders_status
        CHECK (status IN ('new', 'in_work', 'ready', 'issued', 'cancelled')),
    CONSTRAINT fk_orders_customer FOREIGN KEY (customer_id) REFERENCES customers (id),
    CONSTRAINT fk_orders_manager FOREIGN KEY (manager_id) REFERENCES employees (id),
    INDEX ix_orders_created (created_at),
    INDEX ix_orders_status_due (status, due_date)
) ENGINE = InnoDB;

CREATE TABLE order_items (
    id          INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    order_id    INT UNSIGNED   NOT NULL,
    service_id  INT UNSIGNED   NOT NULL,
    quantity    INT UNSIGNED   NOT NULL DEFAULT 1,
    unit_price  DECIMAL(10, 2) NOT NULL,
    CONSTRAINT uq_order_items UNIQUE (order_id, service_id),
    CONSTRAINT ck_order_items_quantity CHECK (quantity > 0),
    CONSTRAINT ck_order_items_price CHECK (unit_price > 0),
    CONSTRAINT fk_items_order FOREIGN KEY (order_id) REFERENCES orders (id) ON DELETE CASCADE,
    CONSTRAINT fk_items_service FOREIGN KEY (service_id) REFERENCES services (id)
) ENGINE = InnoDB;

CREATE TABLE bookings (
    id               INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    order_id         INT UNSIGNED NOT NULL,
    photographer_id  INT UNSIGNED NOT NULL,
    hall_id          INT UNSIGNED NULL COMMENT 'NULL означає виїзну зйомку',
    starts_at        DATETIME     NOT NULL,
    ends_at          DATETIME     NOT NULL,
    status           VARCHAR(20)  NOT NULL DEFAULT 'planned',
    CONSTRAINT ck_bookings_time CHECK (ends_at > starts_at),
    CONSTRAINT ck_bookings_status CHECK (status IN ('planned', 'done', 'cancelled')),
    CONSTRAINT fk_bookings_order FOREIGN KEY (order_id) REFERENCES orders (id) ON DELETE CASCADE,
    CONSTRAINT fk_bookings_photographer FOREIGN KEY (photographer_id) REFERENCES employees (id),
    CONSTRAINT fk_bookings_hall FOREIGN KEY (hall_id) REFERENCES halls (id),
    INDEX ix_bookings_photographer (photographer_id, starts_at),
    INDEX ix_bookings_hall (hall_id, starts_at)
) ENGINE = InnoDB;

CREATE TABLE payments (
    id        INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    order_id  INT UNSIGNED   NOT NULL,
    amount    DECIMAL(10, 2) NOT NULL,
    kind      VARCHAR(20)    NOT NULL,
    method    VARCHAR(10)    NOT NULL,
    paid_at   DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT ck_payments_amount CHECK (amount > 0),
    CONSTRAINT ck_payments_kind CHECK (kind IN ('prepayment', 'final', 'refund')),
    CONSTRAINT ck_payments_method CHECK (method IN ('cash', 'card')),
    CONSTRAINT fk_payments_order FOREIGN KEY (order_id) REFERENCES orders (id),
    INDEX ix_payments_paid (paid_at)
) ENGINE = InnoDB;

-- Журнал складу. Залишок матеріалу = сума надходжень мінус сума списань.
CREATE TABLE stock_movements (
    id             INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    material_id    INT UNSIGNED   NOT NULL,
    order_item_id  INT UNSIGNED   NULL COMMENT 'заповнює тригер під час списання за замовленням',
    kind           VARCHAR(10)    NOT NULL,
    quantity       DECIMAL(12, 3) NOT NULL,
    unit_cost      DECIMAL(10, 2) NOT NULL,
    moved_at       DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT ck_movements_kind CHECK (kind IN ('in', 'out')),
    CONSTRAINT ck_movements_quantity CHECK (quantity > 0),
    CONSTRAINT ck_movements_cost CHECK (unit_cost >= 0),
    CONSTRAINT fk_movements_material FOREIGN KEY (material_id) REFERENCES materials (id),
    CONSTRAINT fk_movements_item FOREIGN KEY (order_item_id) REFERENCES order_items (id),
    INDEX ix_movements_moved (moved_at)
) ENGINE = InnoDB;

-- ---------------------------------------------------------------- Функції та процедури

DELIMITER $$

CREATE FUNCTION material_balance(p_material_id INT UNSIGNED)
RETURNS DECIMAL(14, 3)
READS SQL DATA
BEGIN
    RETURN (
        SELECT COALESCE(SUM(IF(kind = 'in', quantity, -quantity)), 0)
        FROM stock_movements
        WHERE material_id = p_material_id
    );
END$$

CREATE FUNCTION order_debt(p_order_id INT UNSIGNED)
RETURNS DECIMAL(14, 2)
READS SQL DATA
BEGIN
    RETURN (
        SELECT COALESCE(SUM(quantity * unit_price), 0) FROM order_items WHERE order_id = p_order_id
    ) - (
        SELECT COALESCE(SUM(IF(kind = 'refund', -amount, amount)), 0)
        FROM payments WHERE order_id = p_order_id
    );
END$$

-- Правило 1. Фотограф і зал не можуть мати дві зйомки одночасно.
-- Проміжки перетинаються, коли кожен починається раніше, ніж закінчується інший.
CREATE PROCEDURE check_booking(
    p_id INT UNSIGNED, p_photographer_id INT UNSIGNED, p_hall_id INT UNSIGNED,
    p_starts_at DATETIME, p_ends_at DATETIME, p_status VARCHAR(20)
)
BEGIN
    IF p_status <> 'cancelled' THEN
        IF NOT EXISTS (
            SELECT 1 FROM employees WHERE id = p_photographer_id AND position = 'photographer'
        ) THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Зйомку може проводити лише фотограф.';
        END IF;
        IF EXISTS (
            SELECT 1 FROM bookings
            WHERE photographer_id = p_photographer_id AND id <> p_id AND status <> 'cancelled'
              AND starts_at < p_ends_at AND ends_at > p_starts_at
        ) THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Фотограф уже має зйомку в цей час.';
        END IF;
        IF p_hall_id IS NOT NULL AND EXISTS (
            SELECT 1 FROM bookings
            WHERE hall_id = p_hall_id AND id <> p_id AND status <> 'cancelled'
              AND starts_at < p_ends_at AND ends_at > p_starts_at
        ) THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Зал уже зайнятий у цей час.';
        END IF;
    END IF;
END$$

-- Правило 2. Залишок матеріалу не може стати від'ємним.
CREATE PROCEDURE check_balance(p_material_id INT UNSIGNED)
BEGIN
    DECLARE v_message VARCHAR(128);
    IF material_balance(p_material_id) < 0 THEN
        SELECT LEFT(CONCAT('Недостатньо матеріалу на складі: ', name, '.'), 128)
        INTO v_message FROM materials WHERE id = p_material_id;
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = v_message;
    END IF;
END$$

-- Правило 3. Склад замовлення змінюють, лише поки воно нове: далі матеріали вже списано.
CREATE PROCEDURE check_order_is_new(p_order_id INT UNSIGNED)
BEGIN
    IF (SELECT status FROM orders WHERE id = p_order_id) <> 'new' THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Позиції можна змінювати лише в новому замовленні.';
    END IF;
END$$

-- ---------------------------------------------------------------- Тригери

CREATE TRIGGER bookings_before_insert BEFORE INSERT ON bookings FOR EACH ROW
    CALL check_booking(0, NEW.photographer_id, NEW.hall_id, NEW.starts_at, NEW.ends_at, NEW.status)$$

CREATE TRIGGER bookings_before_update BEFORE UPDATE ON bookings FOR EACH ROW
    CALL check_booking(NEW.id, NEW.photographer_id, NEW.hall_id, NEW.starts_at, NEW.ends_at, NEW.status)$$

CREATE TRIGGER order_items_before_insert BEFORE INSERT ON order_items FOR EACH ROW
BEGIN
    CALL check_order_is_new(NEW.order_id);
    -- Ціну фіксуємо в позиції: зміна прайсу не змінить старих замовлень.
    IF NEW.unit_price IS NULL THEN
        SET NEW.unit_price = (SELECT price FROM services WHERE id = NEW.service_id);
    END IF;
END$$

CREATE TRIGGER order_items_before_update BEFORE UPDATE ON order_items FOR EACH ROW
BEGIN
    CALL check_order_is_new(OLD.order_id);
    CALL check_order_is_new(NEW.order_id);
    IF NEW.unit_price IS NULL THEN
        SET NEW.unit_price = (SELECT price FROM services WHERE id = NEW.service_id);
    END IF;
END$$

CREATE TRIGGER order_items_before_delete BEFORE DELETE ON order_items FOR EACH ROW
    CALL check_order_is_new(OLD.order_id)$$

-- Правило 4. Порядок станів: нове -> у роботі -> готове -> видане; скасувати можна лише нове.
CREATE TRIGGER orders_before_update BEFORE UPDATE ON orders FOR EACH ROW
BEGIN
    IF NEW.status <> OLD.status THEN
        IF NOT ((OLD.status = 'new' AND NEW.status IN ('in_work', 'cancelled'))
             OR (OLD.status = 'in_work' AND NEW.status = 'ready')
             OR (OLD.status = 'ready' AND NEW.status = 'issued')) THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Такий перехід між станами не дозволено.';
        END IF;
        IF NEW.status = 'in_work'
           AND NOT EXISTS (SELECT 1 FROM order_items WHERE order_id = NEW.id) THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'У замовленні немає жодної позиції.';
        END IF;
        -- Правило 5. Замовлення з боргом не видають.
        IF NEW.status = 'issued' AND order_debt(NEW.id) > 0 THEN
            SET @order_message = CONCAT('Замовлення не оплачено. Борг: ', order_debt(NEW.id), ' грн.');
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = @order_message;
        END IF;
    END IF;
END$$

-- Правило 6. Коли замовлення йде в роботу, матеріали списуються за нормами.
CREATE TRIGGER orders_after_update AFTER UPDATE ON orders FOR EACH ROW
BEGIN
    IF NEW.status = 'in_work' AND OLD.status = 'new' THEN
        INSERT INTO stock_movements (material_id, order_item_id, kind, quantity, unit_cost)
        SELECT n.material_id, i.id, 'out', n.qty_per_unit * i.quantity,
               COALESCE((SELECT m.unit_cost FROM stock_movements AS m
                         WHERE m.material_id = n.material_id AND m.kind = 'in'
                         ORDER BY m.moved_at DESC, m.id DESC LIMIT 1), 0)
        FROM order_items AS i
        JOIN service_materials AS n ON n.service_id = i.service_id
        WHERE i.order_id = NEW.id;
    END IF;
    IF NEW.status = 'cancelled' AND OLD.status <> 'cancelled' THEN
        UPDATE bookings SET status = 'cancelled' WHERE order_id = NEW.id AND status = 'planned';
    END IF;
END$$

CREATE TRIGGER stock_after_insert AFTER INSERT ON stock_movements FOR EACH ROW
    CALL check_balance(NEW.material_id)$$

CREATE TRIGGER stock_before_update BEFORE UPDATE ON stock_movements FOR EACH ROW
BEGIN
    IF OLD.order_item_id IS NOT NULL
       AND (NEW.quantity <> OLD.quantity OR NEW.kind <> OLD.kind OR NEW.material_id <> OLD.material_id) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Списання за замовленням не можна змінювати.';
    END IF;
END$$

CREATE TRIGGER stock_after_update AFTER UPDATE ON stock_movements FOR EACH ROW
BEGIN
    CALL check_balance(OLD.material_id);
    CALL check_balance(NEW.material_id);
END$$

CREATE TRIGGER stock_before_delete BEFORE DELETE ON stock_movements FOR EACH ROW
BEGIN
    IF OLD.order_item_id IS NOT NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Списання за замовленням не можна видалити.';
    END IF;
END$$

CREATE TRIGGER stock_after_delete AFTER DELETE ON stock_movements FOR EACH ROW
    CALL check_balance(OLD.material_id)$$

DELIMITER ;
