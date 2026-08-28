# Data Dictionary — `transactions.csv`

Dataset transaksi level **item per order**, dari perusahaan retail/e-commerce
fiktif (konsisten dengan Project #1 — Retail Sales Analytics).

| Kolom          | Tipe    | Deskripsi                                                        |
|----------------|---------|-------------------------------------------------------------------|
| `customer_id`  | string  | ID unik customer, format `C00001`                                 |
| `order_id`     | string  | ID unik order/transaksi, format `ORD000001`. Satu order bisa berisi beberapa baris (item) |
| `order_date`   | date    | Tanggal transaksi (`YYYY-MM-DD`)                                  |
| `product_id`   | string  | ID produk                                                          |
| `category`     | string  | Kategori produk (Fashion, Electronics, Home & Living, dst.)       |
| `quantity`     | int     | Jumlah unit dibeli pada baris tersebut                             |
| `unit_price`   | float   | Harga satuan sebelum diskon (Rupiah)                               |
| `discount`     | float   | Persentase diskon (0–0.30)                                         |
| `sales_amount` | float   | Nilai penjualan akhir setelah diskon = `unit_price * quantity * (1 - discount)` |
| `city`         | string  | Kota domisili customer                                             |
| `signup_date`  | date    | Tanggal customer pertama kali terdaftar                            |

**Grain**: 1 baris = 1 item dalam 1 order.
**Kunci turunan penting**: `customer_id` + `order_date` dipakai untuk semua analisis RFM, segmentasi, dan churn.

## Fitur turunan (dibuat di tahap Feature Engineering)

| Fitur                     | Deskripsi |
|----------------------------|-----------|
| `recency`                  | Jumlah hari sejak transaksi terakhir customer (dihitung dari snapshot date) |
| `frequency`                 | Jumlah order unik customer |
| `monetary`                  | Total `sales_amount` customer |
| `avg_order_value`           | `monetary / frequency` |
| `total_orders`              | Sama dengan `frequency` |
| `total_items`               | Total `quantity` yang pernah dibeli |
| `avg_days_between_orders`   | Rata-rata jarak hari antar order berurutan |
| `discount_usage`            | Proporsi item yang dibeli dengan diskon > 0 |
| `customer_lifetime`         | Jumlah hari sejak `signup_date` sampai transaksi terakhir |
| `churn` (label)             | 1 jika `recency >= 90` hari, 0 jika tidak (threshold awal, akan divalidasi di notebook 04) |

## Snapshot date
Analisis menggunakan **snapshot date = 2025-08-31** (dianggap sebagai "hari ini" saat analisis dilakukan).
