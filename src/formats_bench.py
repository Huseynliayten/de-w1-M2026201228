import csv
import json
import statistics
import time
from pathlib import Path
import duckdb
import pyarrow as pa
import pyarrow.parquet as pq

CSV_FILE = "sales_2026201228.csv"
JSONL_FILE = "sales_2026201228.jsonl"
PARQUET_SNAPPY = "sales_2026201228_snappy.parquet"
PARQUET_ZSTD = "sales_2026201228_zstd.parquet"


def parse_amount_float(raw_amount):
    if raw_amount is None:
        return None
    s = str(raw_amount).strip().replace(",", ".")
    if not s:
        return None
    try:
        return float(s)
    except ValueError:
        return None


def csv_to_jsonl(csv_path: str, jsonl_path: str) -> int:
    count = 0
    with open(csv_path, "r", encoding="utf-8", newline="") as fin, open(
        jsonl_path, "w", encoding="utf-8", newline="\n"
    ) as fout:
        reader = csv.DictReader(fin)
        for row in reader:
            rec = {
                "id": int(row["id"]),
                "category": row["category"],
                "store": row["store"],
                "amount": parse_amount_float(row["amount"]),
                "sold_at": row["sold_at"],
            }
            fout.write(json.dumps(rec, ensure_ascii=False) + "\n")
            count += 1
    return count


def csv_to_parquet_arrow(csv_path: str, parquet_path: str, compression: str) -> int:
    ids, categories, stores, amounts, sold_ats = [], [], [], [], []
    with open(csv_path, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            ids.append(int(row["id"]))
            categories.append(row["category"])
            stores.append(row["store"])
            amounts.append(parse_amount_float(row["amount"]))
            sold_ats.append(row["sold_at"])

    table = pa.table(
        {
            "id": pa.array(ids, type=pa.int64()),
            "category": pa.array(categories, type=pa.string()),
            "store": pa.array(stores, type=pa.string()),
            "amount": pa.array(amounts, type=pa.float64()),
            "sold_at": pa.array(sold_ats, type=pa.string()),
        }
    )
    pq.write_table(table, parquet_path, compression=compression)
    return len(ids)


def read_jsonl_test(jsonl_path: str) -> int:
    n = 0
    with open(jsonl_path, "r", encoding="utf-8") as f:
        for line in f:
            json.loads(line)
            n += 1
    return n


def read_parquet_arrow(parquet_path: str) -> int:
    t = pq.read_table(parquet_path)
    return t.num_rows


def read_csv_duckdb(csv_path: str) -> int:
    con = duckdb.connect()
    res = con.execute(
        f"""
        SELECT count(*) FROM read_csv_auto('{csv_path}', header=True)
        """
    ).fetchone()
    con.close()
    return res[0]


def read_parquet_duckdb(parquet_path: str) -> int:
    con = duckdb.connect()
    res = con.execute(f"SELECT count(*) FROM read_parquet('{parquet_path}')").fetchone()
    con.close()
    return res[0]


def bench_runs(fn, runs: int = 3):
    times = []
    for _ in range(runs):
        t0 = time.perf_counter()
        fn()
        times.append(time.perf_counter() - t0)
    return times, statistics.mean(times)


def size_mb(path: str) -> float:
    return Path(path).stat().st_size / (1024 * 1024)


if __name__ == "__main__":
    print("1) Formatlara çevirmə və yazma vaxtları:")
    t0 = time.perf_counter()
    csv_to_jsonl(CSV_FILE, JSONL_FILE)
    t_jsonl_w = time.perf_counter() - t0

    t0 = time.perf_counter()
    csv_to_parquet_arrow(CSV_FILE, PARQUET_SNAPPY, "snappy")
    t_snappy_w = time.perf_counter() - t0

    t0 = time.perf_counter()
    csv_to_parquet_arrow(CSV_FILE, PARQUET_ZSTD, "zstd")
    t_zstd_w = time.perf_counter() - t0

    print(f"  CSV -> JSONL yazma          : {t_jsonl_w:6.3f} s")
    print(f"  CSV -> Parquet(snappy) yazma: {t_snappy_w:6.3f} s")
    print(f"  CSV -> Parquet(zstd) yazma  : {t_zstd_w:6.3f} s")

    print("\n2) Fayl ölçüləri (MB):")
    for label, p in [
        ("CSV", CSV_FILE),
        ("JSON Lines (.jsonl)", JSONL_FILE),
        ("Parquet (snappy)", PARQUET_SNAPPY),
        ("Parquet (zstd)", PARQUET_ZSTD),
    ]:
        print(f"  {label:22s}: {size_mb(p):6.2f} MB")

    print("\n3) Oxuma vaxtları (3 ölçüm və orta vaxt):")
    benchmarks = [
        ("JSONL oxuma (Python)", lambda: read_jsonl_test(JSONL_FILE)),
        ("Parquet snappy (PyArrow)", lambda: read_parquet_arrow(PARQUET_SNAPPY)),
        ("Parquet zstd (PyArrow)", lambda: read_parquet_arrow(PARQUET_ZSTD)),
        ("CSV oxuma (DuckDB)", lambda: read_csv_duckdb(CSV_FILE)),
        ("Parquet snappy (DuckDB)", lambda: read_parquet_duckdb(PARQUET_SNAPPY)),
        ("Parquet zstd (DuckDB)", lambda: read_parquet_duckdb(PARQUET_ZSTD)),
    ]
    for label, fn in benchmarks:
        runs_list, avg_s = bench_runs(fn, runs=3)
        formatted = ", ".join(f"{x:.3f}s" for x in runs_list)
        print(f"  {label:26s}: [{formatted}] | Orta: {avg_s:.3f} s")
        
        print("\n4) Yalnız 'amount' sütununun oxunma vaxtları (3 ölçüm və orta vaxt):")
    import pyarrow.parquet as pq

    for label, path in [("Parquet snappy (PyArrow)", PARQUET_SNAPPY), ("Parquet zstd (PyArrow)", PARQUET_ZSTD)]:
        t_list = []
        for _ in range(3):
            t0 = time.perf_counter()
            tbl = pq.read_table(path, columns=["amount"])
            _ = tbl.num_rows
            t_list.append(time.perf_counter() - t0)
        print(f"  {label:26s}: {[round(x, 3) for x in t_list]} | Orta: {statistics.mean(t_list):.3f} s")

    for label, path in [("Parquet snappy (DuckDB)", PARQUET_SNAPPY), ("Parquet zstd (DuckDB)", PARQUET_ZSTD)]:
        t_list = []
        for _ in range(3):
            t0 = time.perf_counter()
            con = duckdb.connect()
            _ = con.execute(f"SELECT amount FROM read_parquet('{path}')").fetchall()
            con.close()
            t_list.append(time.perf_counter() - t0)
        print(f"  {label:26s}: {[round(x, 3) for x in t_list]} | Orta: {statistics.mean(t_list):.3f} s")