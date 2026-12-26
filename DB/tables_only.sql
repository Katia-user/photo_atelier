-- Лише таблиці та зв'язки, без перевірок і тригерів: для імпорту в редактор ER-діаграм.
CREATE TABLE customers (
    id          INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    full_name   VARCHAR(150) NOT NULL,
    phone       VARCHAR(13)  NOT NULL,
    email       VARCHAR(150) NULL,
    created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_customers_phone UNIQUE (phone)
) ENGINE = InnoDB;

CREATE TABLE employees (
    id         INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    full_name  VARCHAR(150) NOT NULL,
    phone      VARCHAR(13)  NOT NULL,
    position   VARCHAR(20)  NOT NULL,
    hired_at   DATE         NOT NULL,
    is_active  BOOLEAN      NOT NULL DEFAULT TRUE,
    CONSTRAINT uq_employees_phone UNIQUE (phone)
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
    CONSTRAINT fk_services_category FOREIGN KEY (category_id) REFERENCES service_categories (id)
) ENGINE = InnoDB;

CREATE TABLE materials (
    id         INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name       VARCHAR(150)   NOT NULL,
    unit       VARCHAR(10)    NOT NULL,
    min_stock  DECIMAL(12, 3) NOT NULL,
    CONSTRAINT uq_materials_name UNIQUE (name)
) ENGINE = InnoDB;

CREATE TABLE service_materials (
    id            INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    service_id    INT UNSIGNED   NOT NULL,
    material_id   INT UNSIGNED   NOT NULL,
    qty_per_unit  DECIMAL(10, 3) NOT NULL,
    CONSTRAINT uq_service_materials UNIQUE (service_id, material_id),
    CONSTRAINT fk_norms_service FOREIGN KEY (service_id) REFERENCES services (id) ON DELETE CASCADE,
    CONSTRAINT fk_norms_material FOREIGN KEY (material_id) REFERENCES materials (id)
) ENGINE = InnoDB;

CREATE TABLE orders (
    id           INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    customer_id  INT UNSIGNED NOT NULL,
    manager_id   INT UNSIGNED NOT NULL,
    status       VARCHAR(20)  NOT NULL DEFAULT 'new',
    created_at   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    due_date     DATE         NOT NULL,
    note         VARCHAR(255) NULL,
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
    CONSTRAINT fk_items_order FOREIGN KEY (order_id) REFERENCES orders (id) ON DELETE CASCADE,
    CONSTRAINT fk_items_service FOREIGN KEY (service_id) REFERENCES services (id)
) ENGINE = InnoDB;

CREATE TABLE bookings (
    id               INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    order_id         INT UNSIGNED NOT NULL,
    photographer_id  INT UNSIGNED NOT NULL,
    hall_id          INT UNSIGNED NULL,
    starts_at        DATETIME     NOT NULL,
    ends_at          DATETIME     NOT NULL,
    status           VARCHAR(20)  NOT NULL DEFAULT 'planned',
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
    CONSTRAINT fk_payments_order FOREIGN KEY (order_id) REFERENCES orders (id),
    INDEX ix_payments_paid (paid_at)
) ENGINE = InnoDB;

CREATE TABLE stock_movements (
    id             INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    material_id    INT UNSIGNED   NOT NULL,
    order_item_id  INT UNSIGNED   NULL,
    kind           VARCHAR(10)    NOT NULL,
    quantity       DECIMAL(12, 3) NOT NULL,
    unit_cost      DECIMAL(10, 2) NOT NULL,
    moved_at       DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_movements_material FOREIGN KEY (material_id) REFERENCES materials (id),
    CONSTRAINT fk_movements_item FOREIGN KEY (order_item_id) REFERENCES order_items (id),
    INDEX ix_movements_moved (moved_at)
) ENGINE = InnoDB;
