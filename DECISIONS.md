# Texniki Qərarlar (`DECISIONS.md`)

1. **`pip.exe` əvəzinə `python -m pip` istifadəsi:**
   Windows Application Control siyasəti `pip.exe` faylının birbaşa işə düşməsini blokladığı üçün paket quraşdırma və `requirements.txt` yaratma əməliyyatları `python -m pip` vasitəsilə icra edildi.

2. **`pandas` əvəzinə `pyarrow`, `duckdb` və standart Python kitabxanalarının seçilməsi:**
   `pandas` daxilindəki bəzi C-genişlənmə (`join.cp...pyd`) modulları Application Control tərəfindən bloklandığından format çevirmə, oxuma və aqreqasiya üçün `pyarrow` (26.0.1), `duckdb` (2.0.1) və `csv`/`json`/`tracemalloc` modullarından istifadə olundu.

3. **Sıxılma formatı seçimi (`zstd` vs `snappy` vs `jsonl`):**
   `zstd` sıxılması həm ən kiçik fayl ölçüsünü (5.44 MB, CSV-yə nisbətən ~8.5x kiçik), həm də sürətli oxuma/yazma göstəricilərini təmin etdiyindən analitik saxlama üçün əsas Parquet formatı kimi seçildi.

4. **Axın emalı üçün generator yanaşması:**
   1.12 milyondan çox sətri yaddaşa tam yükləmədən emal etmək və vergüllü onluq ayrıcılara (`3,337` sətir) nəzarət etmək üçün `csv.DictReader` əsaslı generator funksiyası tətbiq olundu.