import statistics
import time
import tracemalloc
import duckdb
import pandas as pd
from process_generator import aggregate_by_category_store

CSV_FILE = "sales_2026201228.csv"
PARQUET_ZSTD = "sales_2026201228_zstd.parquet"


def run_generator():
    totals, row_count, bad_count, comma_count, peak_mb = aggregate_by_category_store(CSV_FILE)
    return totals, peak_mb


def run_pandas_chunksize(chunksize: int = 100_000):
    tracemalloc.start()
    totals = {}
    for chunk in pd.read_csv(
        CSV_FILE,
        usecols=["category", "store", "amount"],
        dtype={"category": "string", "store": "string", "amount": "string"},
        chunksize=chunksize,
    ):
        cleaned = pd.to_numeric(
            chunk["amount"].str.replace(",", ".", regex=False).str.strip(),
            errors="coerce",
        ).fillna(0.0)
        grouped = (
            chunk.assign(_amt=cleaned)
            .groupby(["category", "store"], as_index=False)["_amt"]
            .sum()
        )
        for cat, st, val in zip(grouped["category"], grouped["store"], grouped["_amt"]):
            key = (str(cat), str(st))
            totals[key] = totals.get(key, 0.0) + float(val)
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return sorted(totals.items()), peak_bytes / (1024 * 1024)


def run_duckdb_parquet():
    tracemalloc.start()
    con = duckdb.connect()
    rows = con.execute(
        f"""
        SELECT category, store, SUM(amount) AS total_amount
        FROM read_parquet('{PARQUET_ZSTD}')
        GROUP BY category, store
        ORDER BY category, store
        """
    ).fetchall()
    con.close()
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return rows, peak_bytes / (1024 * 1024)


def bench(fn, runs: int = 3):
    times = []
    last_mem = 0.0
    for _ in range(runs):
        t0 = time.perf_counter()
        _, mem = fn()
        times.append(time.perf_counter() - t0)
        last_mem = mem
    return times, statistics.mean(times), last_mem


if __name__ == "__main__":
    gen_times, gen_avg, gen_mem = bench(run_generator, runs=3)
    pd_times, pd_avg, pd_mem = bench(run_pandas_chunksize, runs=3)
    ddb_times, ddb_avg, ddb_mem = bench(run_duckdb_parquet, runs=3)

    gen_rows, _ = run_generator()
    pd_rows, _ = run_pandas_chunksize()
    ddb_rows = {(cat, st): float(val) for cat, st, val in run_duckdb_parquet()[0]}

    gen_dict = dict(gen_rows)
    pd_dict = dict(pd_rows)
    max_diff_pd = max(abs(gen_dict[k] - pd_dict.get(k, 0.0)) for k in gen_dict)
    max_diff_ddb = max(abs(gen_dict[k] - ddb_rows.get(k, 0.0)) for k in gen_dict)

    print("Generator (CSV axını, pandas-sız):")
    print("  Vaxtlar (3 ölçüm):", [round(x, 3) for x in gen_times], "| Orta:", round(gen_avg, 3), "s")
    print(f"  Python tracemalloc yaddaşı: {gen_mem:.2f} MB")

    print("\npandas chunksize (CSV):")
    print("  Vaxtlar (3 ölçüm):", [round(x, 3) for x in pd_times], "| Orta:", round(pd_avg, 3), "s")
    print(f"  Python tracemalloc yaddaşı: {pd_mem:.2f} MB")

    print("\nDuckDB (Parquet zstd):")
    print("  Vaxtlar (3 ölçüm):", [round(x, 3) for x in ddb_times], "| Orta:", round(ddb_avg, 3), "s")
    print(f"  Python tracemalloc yaddaşı: {ddb_mem:.2f} MB")

    print(f"\nMaksimum fərq (Generator vs pandas): {max_diff_pd:.6f}")
    print(f"Maksimum fərq (Generator vs DuckDB): {max_diff_ddb:.6f}")