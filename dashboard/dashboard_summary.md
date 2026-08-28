# Dashboard Data Source

Folder ini berisi panduan membangun dashboard (Power BI / lainnya) dari hasil analisis.

## Sumber data
Gunakan **`data/processed/customer_final_scored.csv`** (dihasilkan dari `notebooks/04_churn_prediction.ipynb`) sebagai sumber utama dashboard. Kolom penting:

- `customer_id`
- `segment` (rule-based RFM: Champions, Loyal, At Risk, dst.)
- `cluster_label` (ML K-Means: High Value, Regular, At Risk, Low Engagement)
- `churn_probability`
- `action` (rekomendasi retention)
- `recency`, `frequency`, `monetary`, `avg_order_value`

## Layout dashboard yang disarankan (sesuai target di README)

```
CUSTOMER ANALYTICS
--------------------------------
Card KPI:
  Total Customers | Active Customers | At Risk Customers | Churn Rate

Bar chart:
  Customer Segments (% distribusi segment)

Bar chart:
  Top Churn Drivers (feature importance dari notebook 04)

Table:
  Priority List -> customer_id | segment | churn_probability | action
  (urutkan churn_probability descending, filter cluster_label = 'High Value')
```

## Cara import ke Power BI
1. Buka Power BI Desktop -> Get Data -> Text/CSV
2. Pilih `data/processed/customer_final_scored.csv`
3. Buat measure DAX untuk KPI, misalnya:
   ```
   Churn Rate = DIVIDE(COUNTROWS(FILTER(customer_final_scored, [churn]=1)), COUNTROWS(customer_final_scored))
   ```
4. Buat visual bar chart untuk `segment` dan `cluster_label`
5. Buat table visual untuk priority list dengan filter `churn_probability >= 0.5`
