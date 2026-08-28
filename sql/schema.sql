-- =====================================================================
-- schema.sql
-- Skema tabel untuk Customer Analytics & Churn Prediction
-- Cocok dijalankan di DuckDB atau PostgreSQL
-- =====================================================================

DROP TABLE IF EXISTS transactions;

CREATE TABLE transactions (
    customer_id   VARCHAR NOT NULL,
    order_id      VARCHAR NOT NULL,
    order_date    DATE    NOT NULL,
    product_id    VARCHAR NOT NULL,
    category      VARCHAR NOT NULL,
    quantity      INTEGER NOT NULL,
    unit_price    NUMERIC(14,2) NOT NULL,
    discount      NUMERIC(4,2)  NOT NULL DEFAULT 0,
    sales_amount  NUMERIC(14,2) NOT NULL,
    city          VARCHAR,
    signup_date   DATE
);

-- Contoh load data (DuckDB):
-- COPY transactions FROM 'data/raw/transactions.csv' (HEADER, DELIMITER ',');

-- View turunan: 1 baris = 1 order (bukan 1 item), untuk mempermudah query RFM
CREATE OR REPLACE VIEW orders AS
SELECT
    customer_id,
    order_id,
    order_date,
    city,
    signup_date,
    SUM(quantity)      AS total_items,
    SUM(sales_amount)  AS order_value,
    AVG(discount)       AS avg_discount_in_order
FROM transactions
GROUP BY customer_id, order_id, order_date, city, signup_date;
