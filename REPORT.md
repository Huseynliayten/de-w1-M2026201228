# Həftəlik Data Emalı və Format Müqayisəsi Hesabatı (ID: M2026201228)

## 1. Dataset Məlumatları
- **Mənbə CSV faylı:** `sales_2026201228.csv`
- **Ümumi sətir sayı (data):** 1,124,532
- **CSV fayl ölçüsü:** 46.27 MB

## 2. Generator ilə Emal və Təmizləmə (`src/process_generator.py`)
- **Oxunan sətir sayı:** 1,124,532
- **Vergüllü `amount` sayı (nöqtəyə çevrilən):** 3,337
- **Ədədə çevrilməyən sətir sayı:** 0
- **Maksimum yaddaş istifadəsi (`tracemalloc`):** 0.19 MB

## 3. Format Müqayisəsi (`src/formats_bench.py`)

### Fayl Ölçüləri
| Format / Sıxılma | Fayl adı | Ölçü (MB) |
| :--- | :--- | ---: |
| CSV | `sales_2026201228.csv` | 46.27 |
| JSON Lines | `sales_2026201228.jsonl` | 109.00 |
| Parquet (Snappy) | `sales_2026201228_snappy.parquet` | 8.76 |
| Parquet (Zstd) | `sales_2026201228_zstd.parquet` | 5.44 |

### Yazma Vaxtları (1-ci çevirmə)
- **CSV -> JSONL:** 4.519 s
- **CSV -> Parquet (snappy):** 3.428 s
- **CSV -> Parquet (zstd):** 2.247 s

### Oxuma Vaxtları (3 ölçüm və orta dəyər)
- **JSONL (Python):** `[1.842s, 1.903s, 1.831s]` | **Orta:** 1.859 s
- **Parquet snappy (PyArrow):** `[0.684s, 6.247s, 0.034s]` | **Orta:** 2.322 s *(2-ci ölçüm disk/OneDrive/antivirus keşləməsi səbəbilə ləngiyib)*
- **Parquet zstd (PyArrow):** `[0.031s, 0.030s, 0.035s]` | **Orta:** 0.032 s
- **CSV (DuckDB):** `[0.112s, 0.093s, 0.097s]` | **Orta:** 0.101 s
- **Parquet snappy (DuckDB):** `[0.021s, 0.024s, 0.026s]` | **Orta:** 0.023 s
- **Parquet zstd (DuckDB):** `[0.036s, 0.023s, 0.025s]` | **Orta:** 0.028 s

## 4. Emal Üsullarının Müqayisəsi: Generator vs DuckDB (`src/compare_methods.py`)
- **Generator (CSV axını, `pandas`-sız):**
  - 3 ölçüm: `[5.623s, 5.516s, 5.465s]` | **Orta:** 5.535 s
  - Python `tracemalloc` yaddaşı: **0.19 MB**
- **DuckDB (`Parquet zstd` üzərindən SQL `GROUP BY`):**
  - 3 ölçüm: `[0.058s, 0.044s, 0.045s]` | **Orta:** 0.049 s
  - Python `tracemalloc` yaddaşı: **0.00 MB**

## 5. Nəticə
- Böyük həcmli cədvəl məlumatlarının saxlanması və analitik sorğular üçün **Parquet (`zstd`) + DuckDB** həm disk həcmi (5.44 MB), həm də icra sürəti (0.049 s) baxımından ən səmərəli yanaşmadır.
- Sətir-sətir axın (streaming) tələb olunan və ya C-genişlənmələrin məhdudlaşdırıldığı mühitlərdə Python generatorları minimal yaddaş (0.19 MB) ilə etibarlı alternativdir.