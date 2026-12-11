# Həftə 1 Hesabatı — Mühit, Formatlar və Böyük Fayllar (ID: M2026201228)

## 1. Data və Səmərəli Format
* **Fayl və həcm:** `sales_2026201228.csv` faylında **1,124,532** sətir və **46.27 MB** həcm var.
* **Ən səmərəli format:** **Parquet (`zstd`)** həm həcm, həm də sütunlu oxunma baxımından ən səmərəli formattır: ölçüsü **5.44 MB**-dır (JSON Lines **109.00 MB**, CSV **46.27 MB**, Parquet `snappy` **8.76 MB**). Eyni data JSON Lines-da açar adlarının (`id`, `category`, `store`, `amount`, `sold_at`) hər sətirdə təkrarlanması səbəbindən CSV-dən böyükdür, Parquet-də isə sütunlu saxlama və sıxılma sayəsində dəfələrlə kiçikdir.

| Format / Üsul | Ölçü (MB) | Yazma (s) | Tam / Sütun Oxuma Ortası (s) |
| :--- | :---: | :---: | :---: |
| CSV (`sales_2026201228.csv`) | 46.27 | — | DuckDB oxuma: `0.099 s` |
| JSON Lines (`.jsonl`) | 109.00 | 4.506 | Python oxuma: `1.805 s` |
| Parquet (`snappy`) | 8.76 | 2.685 | `amount` (PyArrow): `0.004 s` / (DuckDB): `0.170 s` |
| Parquet (`zstd`) | 5.44 | 2.214 | `amount` (PyArrow): `0.006 s` / (DuckDB): `0.164 s` |

## 2. `store` Sütununda Vergül və Sütunların Sürüşməməsi
* `store` sütununda vergül olan dəyərlər (məsələn, `Bakı, Nərimanov`) CSV faylında **qoşa dırnaq (`"Bakı, Nərimanov"`) daxilində** saxlanılır.
* CSV standartına (RFC 4180) əsasən dırnaq daxilindəki vergül ayırıcı sayılmır, buna görə `csv` modulu və DuckDB oxuyarkən sütunlar sürüşmür; DuckDB `DESCRIBE` yoxlamasında isə `amount` sütunu bəzi sətirlərdəki vergüllü onluq ayrıcıya görə `VARCHAR` kimi təxmin edilir.

## 3. Ədədə Çevrilməyən Sətirlərin Emalı və Təsiri
* Generator emalı zamanı vergüllü onluq ayrıcıya malik **3,337** sətir aşkarlandı; vergül nöqtəyə çevrilərək (`replace(",", ".")`) düzgün ədədə (`float`) çevrildi.
* Bu emal həmin 3,337 sətrin itirilməsinin qarşısını aldı, aqreqasiya nəticələrinin tamlığını qorudu və generator emalını cəmi **0.19 MB** pik yaddaşla (`tracemalloc`) tamamladı.

## 4. Üsul Müqayisəsi və Kəşf Edilən Alətlər
* **Metod müqayisəsi:** Generator yanaşması (`process_generator.py`) bütün faylı **0.19 MB** yaddaşla emal etsə də, tam axın aqreqasiyasında **5.535 s** çəkir; `DuckDB` SQL aqreqasiyası isə eyni datanı **0.049 s** müddətdə yekunlaşdırır (yerli mühitdə Windows Application Control `pandas` C-modullarını blokladığı üçün `pandas chunksize` əvəzinə `pyarrow` və `duckdb` istifadə olunub).
* **Sınanan alətlər (`ParquetFile.metadata` və `DESCRIBE`):** `ParquetFile.metadata` (`2` row group, `ZSTD` sıxılma) və DuckDB `DESCRIBE` yoxlamasından öyrəndim ki, sütunlu metadata və tip təxmini bütün faylı oxumadan strukturu və sıxılmanı dərhal görməyə imkan verir.