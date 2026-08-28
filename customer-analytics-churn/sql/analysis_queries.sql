-- =====================================================================
-- analysis_queries.sql
-- Query untuk menjawab pertanyaan-pertanyaan management (lihat README).
-- Ditulis dalam dialek DuckDB/PostgreSQL.
-- =====================================================================

-- ------------------------------------------------------------------
-- Q1. "Siapa customer paling bernilai?"
-- Top 20 customer berdasarkan total belanja (monetary)
-- ------------------------------------------------------------------
SELECT
    customer_id,
    COUNT(DISTINCT order_id)      AS frequency,
    SUM(sales_amount)             AS monetary,
    ROUND(AVG(order_value), 0)    AS avg_order_value
FROM orders
GROUP BY customer_id
ORDER BY monetary DESC
LIMIT 20;

-- ------------------------------------------------------------------
-- Q2. "Customer mana yang mulai tidak aktif?"
-- Recency per customer, urutkan dari yang paling lama tidak beli
-- Snapshot date di-hardcode agar konsisten dengan notebook
-- ------------------------------------------------------------------
SELECT
    customer_id,
    MAX(order_date)                                   AS last_order_date,
    DATE '2025-08-31' - MAX(order_date)                AS recency_days
FROM orders
GROUP BY customer_id
ORDER BY recency_days DESC
LIMIT 20;

-- ------------------------------------------------------------------
-- Q3. "Berapa banyak customer yang berpotensi churn?"
-- Menggunakan threshold awal recency >= 90 hari
-- ------------------------------------------------------------------
WITH recency_cte AS (
    SELECT
        customer_id,
        DATE '2025-08-31' - MAX(order_date) AS recency_days
    FROM orders
    GROUP BY customer_id
)
SELECT
    COUNT(*) FILTER (WHERE recency_days >= 90) AS churned_customers,
    COUNT(*)                                    AS total_customers,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE recency_days >= 90) / COUNT(*), 2
    ) AS churn_rate_pct
FROM recency_cte;

-- ------------------------------------------------------------------
-- Q4. "Karakteristik customer yang churn seperti apa?"
-- Bandingkan rata-rata frequency, monetary, AOV, discount_usage
-- antara customer churn vs tidak churn
-- ------------------------------------------------------------------
WITH cust_agg AS (
    SELECT
        t.customer_id,
        COUNT(DISTINCT t.order_id)                         AS frequency,
        SUM(t.sales_amount)                                 AS monetary,
        SUM(t.sales_amount) / COUNT(DISTINCT t.order_id)    AS avg_order_value,
        AVG(CASE WHEN t.discount > 0 THEN 1 ELSE 0 END)     AS discount_usage,
        DATE '2025-08-31' - MAX(t.order_date)               AS recency_days
    FROM transactions t
    GROUP BY t.customer_id
)
SELECT
    CASE WHEN recency_days >= 90 THEN 'churn' ELSE 'active' END AS status,
    COUNT(*)                       AS n_customers,
    ROUND(AVG(frequency), 2)       AS avg_frequency,
    ROUND(AVG(monetary), 0)        AS avg_monetary,
    ROUND(AVG(avg_order_value), 0) AS avg_aov,
    ROUND(AVG(discount_usage), 2)  AS avg_discount_usage
FROM cust_agg
GROUP BY status;

-- ------------------------------------------------------------------
-- Q5. "Customer mana yang harus diprioritaskan untuk retention campaign?"
-- Kandidat: recency tinggi (mulai tidak aktif) TAPI monetary historis tinggi
-- (high value, at risk) -> dilengkapi churn_probability di notebook 04
-- ------------------------------------------------------------------
WITH cust_agg AS (
    SELECT
        t.customer_id,
        COUNT(DISTINCT t.order_id)           AS frequency,
        SUM(t.sales_amount)                   AS monetary,
        DATE '2025-08-31' - MAX(t.order_date) AS recency_days
    FROM transactions t
    GROUP BY t.customer_id
),
ranked AS (
    SELECT
        *,
        NTILE(5) OVER (ORDER BY monetary DESC) AS monetary_quintile
    FROM cust_agg
)
SELECT customer_id, frequency, monetary, recency_days
FROM ranked
WHERE recency_days BETWEEN 60 AND 120   -- mulai tidak aktif, belum "lost" total
  AND monetary_quintile = 1             -- termasuk 20% teratas dari sisi nilai
ORDER BY monetary DESC
LIMIT 50;

-- ------------------------------------------------------------------
-- Q6. Distribusi kategori produk paling laris per segment (opsional,
-- pelengkap analisis discount usage & preferensi produk)
-- ------------------------------------------------------------------
SELECT
    category,
    COUNT(DISTINCT order_id) AS n_orders,
    SUM(sales_amount)        AS total_sales,
    ROUND(AVG(discount), 2)  AS avg_discount
FROM transactions
GROUP BY category
ORDER BY total_sales DESC;
