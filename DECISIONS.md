# Qərar Jurnalı — M2026201228

## Qərar 1: Analitik saxlama üçün Parquet (`zstd`) seçimi
- **Seçilən:** `Parquet` (`zstd` sıxılması ilə, `5.44 MB`).
- **Rədd edilən alternativlər:** `JSON Lines` (`109.00 MB`), `CSV` (`46.27 MB`) və `Parquet` (`snappy`, `8.76 MB`).
- **Səbəb:** `1,124,532` sətri olan `46.27 MB` datada `zstd` ən kiçik disk həcmini (`5.44 MB`) və `2.214 s` yazma sürətini təmin edir, sütunlu oxumada (`amount` üçün `0.006 s` PyArrow ilə) səmərəli işləyir.

## Qərar 2: Axın emalı üçün Python generatoru və `replace(",", ".")` normalizasiyası
- **Seçilən:** Sətir-sətir Python generatoru və vergüllü onluq ayrıcıların nöqtəyə çevrilməsi (`3,337` sətir).
- **Rədd edilən alternativlər:** Bütün faylı siyahıya/yaddaşa yığmaq və ya çevrilməyən sətirləri səssizcə buraxmaq.
- **Səbəb:** Generator `0.19 MB` pik yaddaşla sabit qalır, vergül normalizasiyası isə `3,337` sətrin məlumat itkisi olmadan hesablamaya daxil edilməsini təmin edir.

## Qərar 3: Aqreqasiya və müqayisədə `DuckDB` + `pandas chunksize` yanaşması
- **Seçilən:** `DuckDB` (`0.048 s` orta aqreqasiya) və `replace(",", ".")` normalizasiyalı `pandas chunksize` (`4.864 s`, `7.27 MB` `tracemalloc` yaddaş).
- **Rədd edilən alternativlər:** Yalnız tək üsulla məhdudlaşmaq və ya `pandas` hissəsində vergülü `replace(",", "")` ilə silmək (bu halda `533,363.40` məbləğ fərqi yaranırdı).
- **Səbəb:** Üç üsulun müqayisəsi göstərdi ki, `DuckDB` ən sürətli həlldir (`0.048 s`), vergül normalizasiyası eyniləşdirildikdə isə `pandas chunksize` və `DuckDB` nəticələri generator ilə `0.000000` fərqlə üst-üstə düşür.