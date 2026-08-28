"""
generate_dataset.py
--------------------
Menghasilkan dataset transaksi customer sintetis untuk Project #2:
Customer Analytics & Churn Prediction.

Dataset ini didesain agar KONSISTEN dengan Project #1 (Retail Sales Analytics):
- Nama kolom, kategori produk, dan gaya data sengaja dibuat mirip,
  seolah-olah berasal dari perusahaan retail/e-commerce yang sama.
- Berisi pola customer yang realistis: ada yang loyal (frequency tinggi,
  recency rendah), ada yang mulai tidak aktif (recency tinggi), dan ada
  yang sudah lama churn -- sehingga label churn nantinya tidak sekadar
  hasil random, tapi punya struktur yang bisa dipelajari model.

Output: data/raw/transactions.csv
"""

import numpy as np
import pandas as pd
from datetime import timedelta

np.random.seed(42)

# ---------------------------------------------------------------
# 1. Setup dasar
# ---------------------------------------------------------------
N_CUSTOMERS = 5000
SNAPSHOT_DATE = pd.Timestamp("2026-08-26")   # "hari ini" untuk analisis
START_DATE = pd.Timestamp("2021-01-01")      # histori transaksi mulai dari sini

categories = [
    "Fashion", "Electronics", "Home & Living", "Beauty & Personal Care",
    "Sports & Outdoor", "Groceries", "Books & Stationery", "Baby & Kids",
]

city_list = [
    "Jakarta", "Bandung", "Surabaya", "Medan", "Semarang",
    "Makassar", "Yogyakarta", "Palembang", "Denpasar", "Malang",
]

price_range = {
    "Fashion": (50_000, 500_000),
    "Electronics": (150_000, 8_000_000),
    "Home & Living": (30_000, 1_200_000),
    "Beauty & Personal Care": (20_000, 350_000),
    "Sports & Outdoor": (50_000, 1_500_000),
    "Groceries": (10_000, 250_000),
    "Books & Stationery": (15_000, 200_000),
    "Baby & Kids": (25_000, 600_000),
}

# ---------------------------------------------------------------
# 2. Buat "persona" customer -> menentukan pola beli tiap customer
#    Ini kunci supaya dataset punya struktur RFM & churn yang realistis
# ---------------------------------------------------------------
segments = np.random.choice(
    ["champion", "loyal", "potential", "at_risk", "hibernating", "lost"],
    size=N_CUSTOMERS,
    p=[0.10, 0.18, 0.20, 0.17, 0.15, 0.20],
)

customer_ids = [f"C{str(i).zfill(5)}" for i in range(1, N_CUSTOMERS + 1)]
cities = np.random.choice(city_list, size=N_CUSTOMERS)
signup_offset_days = np.random.randint(0, 600, size=N_CUSTOMERS)
signup_dates = START_DATE + pd.to_timedelta(signup_offset_days, unit="D")

# parameter tiap segment: (rata2 frekuensi/bulan, rentang hari sejak transaksi
# terakhir, rata2 nilai order, kecenderungan pakai diskon)
segment_params = {
    "champion":    dict(freq_per_month=(3.5, 1.0), recency_days=(1, 20),   aov=(400_000, 150_000), disc=0.55),
    "loyal":       dict(freq_per_month=(2.0, 0.7), recency_days=(1, 35),   aov=(300_000, 120_000), disc=0.45),
    "potential":   dict(freq_per_month=(1.2, 0.5), recency_days=(5, 55),   aov=(220_000, 100_000), disc=0.40),
    "at_risk":     dict(freq_per_month=(1.0, 0.5), recency_days=(60, 110), aov=(250_000, 130_000), disc=0.35),
    "hibernating": dict(freq_per_month=(0.5, 0.3), recency_days=(100, 200),aov=(150_000, 80_000),  disc=0.25),
    "lost":        dict(freq_per_month=(0.3, 0.2), recency_days=(180, 500),aov=(130_000, 70_000),  disc=0.20),
}

rows = []
order_counter = 1

for idx in range(N_CUSTOMERS):
    cid = customer_ids[idx]
    seg = segments[idx]
    p = segment_params[seg]
    signup = signup_dates[idx]

    last_txn_gap = np.random.randint(p["recency_days"][0], p["recency_days"][1] + 1)
    last_txn_date = SNAPSHOT_DATE - timedelta(days=int(last_txn_gap))
    last_txn_date = max(last_txn_date, signup + timedelta(days=1))

    active_span_days = max((last_txn_date - signup).days, 1)
    months_active = max(active_span_days / 30.0, 1)

    freq_mean = max(np.random.normal(*p["freq_per_month"]), 0.05)
    n_orders = max(int(np.round(freq_mean * months_active)), 1)
    n_orders = min(n_orders, 120)  # batasi outlier ekstrem

    # sebar tanggal order antara signup dan last_txn_date, order terakhir = last_txn_date
    if n_orders == 1:
        order_dates = [last_txn_date]
    else:
        span = (last_txn_date - signup).days
        offsets = sorted(np.random.choice(range(0, span + 1), size=n_orders - 1, replace=True))
        order_dates = [signup + timedelta(days=int(o)) for o in offsets] + [last_txn_date]

    for od in order_dates:
        order_id = f"ORD{str(order_counter).zfill(6)}"
        order_counter += 1
        n_items = np.random.randint(1, 5)
        for _ in range(n_items):
            cat = np.random.choice(categories)
            lo, hi = price_range[cat]
            unit_price = int(np.random.uniform(lo, hi) / 1000) * 1000
            quantity = np.random.randint(1, 4)
            use_discount = np.random.rand() < p["disc"]
            discount = round(np.random.uniform(0.05, 0.30), 2) if use_discount else 0.0
            sales_amount = round(unit_price * quantity * (1 - discount), 2)

            rows.append({
                "customer_id": cid,
                "order_id": order_id,
                "order_date": od.strftime("%Y-%m-%d"),
                "product_id": f"P{np.random.randint(1000, 9999)}",
                "category": cat,
                "quantity": quantity,
                "unit_price": unit_price,
                "discount": discount,
                "sales_amount": sales_amount,
                "city": cities[idx],
                "signup_date": signup.strftime("%Y-%m-%d"),
            })

df = pd.DataFrame(rows)
df = df.sort_values(["customer_id", "order_date"]).reset_index(drop=True)

out_path = "transactions.csv"
df.to_csv(out_path, index=False)

print(f"Rows: {len(df):,}")
print(f"Customers: {df['customer_id'].nunique():,}")
print(f"Orders: {df['order_id'].nunique():,}")
print(f"Date range: {df['order_date'].min()} to {df['order_date'].max()}")
print(df.head())
