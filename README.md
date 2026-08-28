# Project #2 — Customer Analytics & Churn Prediction

Business case, bukan sekadar `KMeans.ipynb -> accuracy -> selesai`.

## Business Scenario

Kamu berperan sebagai **Data Analyst di perusahaan retail/e-commerce Indonesia**
(konsisten dengan dataset Project #1). Management punya 5 pertanyaan:

1. Siapa customer paling bernilai?
2. Customer mana yang mulai tidak aktif?
3. Berapa banyak customer yang berpotensi churn?
4. Karakteristik customer yang churn seperti apa?
5. Customer mana yang harus diprioritaskan untuk retention campaign?

Kelima pertanyaan ini dijawab langsung di sepanjang notebook & SQL query di repo ini.

## Alur Project

```
Raw Customer Transactions
        |
Data Understanding        -> notebooks/01_data_understanding.ipynb
        |
Data Cleaning              (terintegrasi di 01, lihat bagian "Anomali dasar")
        |
SQL Analysis               -> sql/schema.sql, sql/analysis_queries.sql
        |
RFM Analysis                -> notebooks/02_rfm_analysis.ipynb
        |
Customer Segmentation       -> notebooks/03_customer_segmentation.ipynb
        |
Feature Engineering         -> notebooks/04_churn_prediction.ipynb (bagian awal)
        |
Churn Prediction            -> notebooks/04_churn_prediction.ipynb
        |
Model Evaluation             -> notebooks/04_churn_prediction.ipynb
        |
Business Insight             -> notebooks/04_churn_prediction.ipynb (feature importance)
        |
Recommendation                -> notebooks/04_churn_prediction.ipynb + dashboard/
```

## Struktur Repository

```
customer-analytics-churn/
|
|-- data/
|   |-- raw/
|   |   |-- transactions.csv          # dataset transaksi mentah (327K baris, 5.000 customer)
|   |   |-- generate_dataset.py       # script pembuat dataset sintetis
|   |   `-- data_dictionary.md        # penjelasan tiap kolom
|   `-- processed/
|       |-- rfm_table.csv             # hasil notebook 02
|       |-- rfm_with_clusters.csv     # hasil notebook 03
|       `-- customer_final_scored.csv # hasil akhir notebook 04 (skor churn + rekomendasi)
|
|-- sql/
|   |-- schema.sql                    # skema tabel + view `orders`
|   `-- analysis_queries.sql          # query jawab 5 pertanyaan management
|
|-- notebooks/
|   |-- 01_data_understanding.ipynb
|   |-- 02_rfm_analysis.ipynb
|   |-- 03_customer_segmentation.ipynb
|   `-- 04_churn_prediction.ipynb
|
|-- models/                            # tempat simpan model (.pkl) bila diperlukan
|-- reports/                           # tempat laporan/insight tertulis
|-- dashboard/
|   `-- dashboard_summary.md          # panduan bangun dashboard Power BI
|
|-- README.md
`-- requirements.txt
```

## Dataset

Transaksi level item dengan kolom: `customer_id, order_id, order_date, product_id,
category, quantity, unit_price, discount, sales_amount` (+ `city`, `signup_date`).
Lihat detail lengkap di `data/raw/data_dictionary.md`.

Fitur customer yang diturunkan: `recency, frequency, monetary, avg_order_value,
total_orders, total_items, avg_days_between_orders, discount_usage, customer_lifetime`.

Dataset ini **sintetis tapi terstruktur**: setiap customer punya "persona" pembelian
(champion, loyal, potential, at_risk, hibernating, lost) sehingga pola RFM dan churn
yang muncul realistis — bukan angka acak.

## Bagian 1 — RFM Analysis
Recency, Frequency, Monetary dihitung per customer, diberi skor kuintil (1-5),
lalu disegmentasi rule-based: **Champions, Loyal Customers, Potential Loyalists,
At Risk, Hibernating, Lost**. Lihat `notebooks/02_rfm_analysis.ipynb`.

## Bagian 2 — Customer Segmentation
Membandingkan segmentasi rule-based RFM dengan **K-Means Clustering**.
Cluster diberi label bisnis (High Value, Regular, At Risk, Low Engagement) —
karena cluster number saja tidak bermakna sampai diinterpretasikan.
Lihat `notebooks/03_customer_segmentation.ipynb`.

## Bagian 3 — Churn Prediction
Churn didefinisikan awal sebagai **tidak transaksi >= 90 hari**, lalu divalidasi
terhadap distribusi jarak antar order (bukan angka sembarang). Model:
**Logistic Regression** (baseline) dibandingkan dengan **Random Forest**.
XGBoost/LightGBM sengaja belum dipakai — baseline harus dipahami dulu.

## Bagian 4 — Evaluasi Model
Bukan hanya accuracy. Karena kelas churn tidak seimbang, evaluasi memakai
**Precision, Recall, F1-score, ROC-AUC, Confusion Matrix**, dengan penekanan pada
Recall kelas churn — karena **False Negative** (customer akan churn tapi dianggap
aman) lebih mahal secara bisnis daripada **False Positive**.

## Bagian 5 — Interpretasi Model
Feature importance Random Forest diterjemahkan menjadi insight bisnis:
> Customer dengan pola pembelian yang mulai melebar (avg_days_between_orders naik)
> dan frequency rendah punya kecenderungan churn lebih besar.

## Bagian 6 — Business Recommendation

| Segment | Rekomendasi |
|---|---|
| At Risk + High Value | Prioritize personalized retention campaign |
| Low Value + Low Engagement | Low-cost automated campaign |
| Champions | Loyalty program / cross-selling / referral |

Alur akhir: `Customer -> Segment -> Churn Probability -> Action`,
hasil akhirnya tersimpan di `data/processed/customer_final_scored.csv`
dan siap dipakai sebagai sumber dashboard (lihat `dashboard/dashboard_summary.md`).

## Cara Menjalankan

```bash
# 1. Setup environment
pip install -r requirements.txt

# 2. (Opsional) Generate ulang dataset
cd data/raw
python generate_dataset.py

# 3. (Opsional) Load ke DuckDB & jalankan SQL analysis
duckdb
D CREATE TABLE transactions AS SELECT * FROM read_csv_auto('data/raw/transactions.csv');
D .read sql/schema.sql
D .read sql/analysis_queries.sql

# 4. Jalankan notebook berurutan
jupyter notebook notebooks/01_data_understanding.ipynb
# lanjut 02 -> 03 -> 04
```

## Tech Stack
Python (Pandas, NumPy) - Matplotlib - SQL (DuckDB/PostgreSQL) - Scikit-learn - Power BI - Git/GitHub.
Ditambahkan nanti jika perlu: SHAP, FastAPI.

## Hasil Kunci (dari run notebook)
- Total customer: 5.000
- Distribusi segmen (rule-based): Champions ~31%, Loyal ~22%, Lost ~20%, At Risk ~15%, Potential ~7%, Hibernating ~4%
- Distribusi cluster (K-Means): High Value ~37%, Regular ~34%, At Risk ~17%, Low Engagement ~13%
- Customer dengan churn probability >= 0.5: ~2.130 dari 5.000 (~43%)

## Kaitan dengan Project #1
> Project #1 (Retail Sales Analytics): "Saya bisa menganalisis data bisnis."
> Project #2 (Customer Analytics & Churn Prediction): "Saya bisa melakukan customer
> analytics dan menggunakan machine learning untuk menjawab pertanyaan bisnis."
