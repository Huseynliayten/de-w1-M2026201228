# Həftə 1 Hesabatı — Mühit, Formatlar və Böyük Fayllar (ID: M2026201228)

## 1. Data və Səmərəli Format
- **Fayl və həcm:** `sales_2026201228.csv` faylında **1,124,532** sətir və **46.27 MB** həcm var.
- **Ən səmərəli format:** **Parquet (`zstd`)** həm həcm, həm də sütunlu oxunma baxımından ən səmərəli formattır: ölçüsü **5.44 MB**-dır (JSON Lines **109.00 MB**, CSV **46.27 MB**, Parquet `snappy` **8.76 MB**). Eyni data JSON Lines-da açar adlarının (`id`, `category`, `store`, `amount`, `sold_at`) hər sətirdə təkrarlanması səbəbindən CSV-dən böyükdür, Parquet-də isə sütunlu saxlama və sıxılma sayəsində dəfələrlə kiçikdir.

| Format / Üsul | Ölçü (MB) | Yazma (s) | Tam / Sütun Oxuma Ortası (s) |
| :--- | :---: | :---: | :---: |
| CSV (`sales_2026201228.csv`) | 46.27 | — | DuckDB oxuma: `0.099 s` |
| JSON Lines (`.jsonl`) | 109.00 | 4.506 | Python oxuma: `1.805 s` |
| Parquet (`snappy`) | 8.76 | 2.685 | `amount` (PyArrow): `0.004 s` / (DuckDB): `0.170 s` |
| Parquet (`zstd`) | 5.44 | 2.214 | `amount` (PyArrow): `0.006 s` / (DuckDB): `0.164 s` |

## 2. `store` Sütununda Vergül və Sütunların Sürüşməməsi
- `store` sütununda vergül olan dəyərlər (məsələn, `Bakı, Nərimanov`) CSV faylında **qoşa dırnaq (`"Bakı, Nərimanov"`) daxilində** saxlanılır.
- CSV standartına (RFC 4180) əsasən dırnaq daxilindəki vergül ayırıcı sayılmır, buna görə `csv` modulu və DuckDB oxuyarkən sütunlar sürüşmür; DuckDB `DESCRIBE` yoxlamasında isə `amount` sütunu bəzi sətirlərdəki vergüllü onluq ayrıcıya görə `VARCHAR` kimi təxmin edilir.

## 3. Ədədə Çevrilməyən Sətirlərin Emalı və Təsiri
- Generator emalı zamanı vergüllü onluq ayrıcıya malik **3,337** sətir aşkarlandı; vergül nöqtəyə çevrilərək (`replace(",", ".")`) düzgün ədədə (`float`) çevrildi.
- Bu emal həmin 3,337 sətrin itirilməsinin qarşısını aldı, aqreqasiya nəticələrinin tamlığını qorudu və generator emalını cəmi **0.19 MB** pik yaddaşla (`tracemalloc`) tamamladı.

## 4. Üç Üsulun Müqayisəsi və Kəşf Edilən Alətlər

| Üsul | Orta Müddət (s) | Python `tracemalloc` Yaddaş (MB) | Generator ilə Maksimum Fərq |
| :--- | :---: | :---: | :---: |
| Generator (CSV axını) | 5.847 | 0.19 | — |
| `pandas chunksize` (CSV) | 4.864 | 7.27 | 0.000000 |
| `DuckDB` (Parquet `zstd`) | 0.048 | 0.00 | 0.000000 |

- **Nəticələrin eyniliyi və fərqin izahı:** İlk yoxlamada `pandas chunksize` vergülü minlik ayırıcı kimi sildikdə (`replace(",", "")`) Generator ilə **533,363.40** fərq yarandı; çünki `process_generator.py` faylında vergül ondalıq ayırıcı kimi nöqtəyə (`replace(",", ".")`) çevrilirdi. Vergül emalı eyniləşdirildikdən sonra hər üç üsulun cəmləri tam üst-üstə düşdü (`0.000000` fərq).
- **Sınanan alətlər (`ParquetFile.metadata` və `DESCRIBE`):** `ParquetFile.metadata` (`2` row group, `ZSTD` sıxılma) və DuckDB `DESCRIBE` yoxlamasından öyrəndim ki, sütunlu metadata və tip təxmini bütün faylı oxumadan strukturu və sıxılmanı dərhal görməyə imkan verir.