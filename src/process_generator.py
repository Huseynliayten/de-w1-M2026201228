import csv
import tracemalloc
from collections import defaultdict


def read_sales_rows(filepath: str):
    with open(filepath, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            yield row


def parse_amount(raw_amount):
    if raw_amount is None:
        return None, False
    text = str(raw_amount).strip()
    if not text:
        return None, False
    normalized = text.replace(",", ".")
    try:
        return float(normalized), True
    except ValueError:
        return None, False


def aggregate_by_category_store(filepath: str):
    tracemalloc.start()

    totals = defaultdict(float)
    row_count = 0
    unconvertible_count = 0
    comma_fixed_count = 0

    for row in read_sales_rows(filepath):
        row_count += 1
        raw_amt = row.get("amount")
        if raw_amt is not None and "," in str(raw_amt):
            comma_fixed_count += 1

        val, ok = parse_amount(raw_amt)
        if not ok:
            unconvertible_count += 1
            continue

        key = (row["category"], row["store"])
        totals[key] += val

    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    peak_mb = peak_bytes / (1024 * 1024)
    return dict(totals), row_count, unconvertible_count, comma_fixed_count, peak_mb


if __name__ == "__main__":
    csv_path = "sales_2026201228.csv"
    totals, row_count, bad_count, comma_count, peak_mb = aggregate_by_category_store(csv_path)

    print(f"Oxunan sətir sayı: {row_count}")
    print(f"Vergüllü amount sayı (düzəldilən): {comma_count}")
    print(f"Ədədə çevrilməyən sətir sayı: {bad_count}")
    print(f"Maksimum yaddaş istifadəsi (tracemalloc): {peak_mb:.2f} MB")
    print("\nİlk 10 (kateqoriya, mağaza) cəmi:")
    for (cat, store), total in sorted(totals.items())[:10]:
        print(f"  {cat} | {store}: {total:,.2f}")