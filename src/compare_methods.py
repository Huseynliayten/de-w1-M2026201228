import statistics
import time
import tracemalloc
import duckdb
from process_generator import aggregate_by_category_store

CSV_FILE = "sales_2026201228.csv"
PARQUET_ZSTD = "sales_2026201228_zstd.parquet"


def run_generator():
    totals, row_count, bad_count, comma_count, peak_mb = aggregate_by_category_store(CSV_FILE)
    return totals, peak_mb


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
    ddb_times, ddb_avg, ddb_mem = bench(run_duckdb_parquet, runs=3)

    print("Generator (CSV axını, pandas-sız):")
    print("  Vaxtlar (3 ölçüm):", [round(x, 3) for x in gen_times], "| Orta:", round(gen_avg, 3), "s")
    print(f"  Python tracemalloc yaddaşı: {gen_mem:.2f} MB")

    print("\nDuckDB (Parquet zstd üzərindən SQL GROUP BY):")
    print("  Vaxtlar (3 ölçüm):", [round(x, 3) for x in ddb_times], "| Orta:", round(ddb_avg, 3), "s")
    print(f"  Python tracemalloc yaddaşı: {ddb_mem:.2f} MB")