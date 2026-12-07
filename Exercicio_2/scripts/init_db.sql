CREATE TABLE customers_relational (
 customer_id INT PRIMARY KEY,
 name VARCHAR(100), email VARCHAR(150), city VARCHAR(80), updated_at DATETIME2
);
CREATE TABLE orders_relational (
 order_id INT PRIMARY KEY, customer_id INT, product VARCHAR(100),
 qty INT, unit_price DECIMAL(12,2), order_ts DATETIME2
);
INSERT INTO customers_relational VALUES
(109,'Igor Martins','igor@email.com','Porto Alegre','2026-11-05 10:00:00'),
(110,'Julia Castro','julia@email.com','Fortaleza','2026-11-05 11:00:00');
INSERT INTO orders_relational VALUES
(5012,109,'SSD',1,499.90,'2026-11-06 14:00:00'),
(5013,110,'Teclado',2,199.90,'2026-11-06 15:10:00');
