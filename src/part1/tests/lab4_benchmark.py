"""Lab 4 (ayrı zəncirli və açıq ünvanlı heş cədvəlləri) empirik ölçməsi.

İşə salma:  cd src/part1/tests && python lab4_benchmark.py
Nəticələr:  src/part1/test_results/ qovluğunda (CSV + PNG).
"""

import csv
import os
import platform
import random
import statistics
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lab4"))

from separate_chaining import Book, SeparateChainingHash, random_isbn
from open_addressing import LINEAR, QUADRATIC, OpenAddressingHash, random_ip

SIZES = [1000, 5000, 10000]
REPEATS = 3
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "test_results")


def timed(fn):
    start = time.perf_counter()
    fn()
    return (time.perf_counter() - start) * 1000.0  # ms


def median_ms(setup, run):
    values = []
    for _ in range(REPEATS):
        context = setup()
        values.append(timed(lambda: run(context)))
    return statistics.median(values)


def bench_chaining():
    rows = []
    for n in SIZES:
        rng = random.Random(100 + n)
        isbns = []
        seen = set()
        while len(isbns) < n:
            candidate = random_isbn(rng)
            if candidate not in seen:
                seen.add(candidate)
                isbns.append(candidate)
        books = [Book(isbn, "Kitab %d" % i, "Muellif %d" % (i % 9), True)
                 for i, isbn in enumerate(isbns)]

        def build():
            table = SeparateChainingHash(101)
            for book in books:
                table.insert(book)
            return table

        insert = median_ms(lambda: None, lambda _: build())
        find = median_ms(build, lambda table: [table.find_by_isbn(isbn) for isbn in isbns])
        remove = median_ms(build, lambda table: [table.remove(isbn) for isbn in isbns])

        table = build()
        chains = table.chain_lengths()
        rows.append([n, round(insert, 4), round(find, 4), round(remove, 4),
                     table.table_size(), max(chains),
                     round(sum(1 for c in chains if c > 0) / table.table_size(), 4)])
    return rows


def bench_open_addressing():
    rows = []
    for n in SIZES:
        rng = random.Random(200 + n)
        ips = []
        seen = set()
        while len(ips) < n:
            candidate = random_ip(rng)
            if candidate not in seen:
                seen.add(candidate)
                ips.append(candidate)

        for mode, name in ((LINEAR, "LINEAR"), (QUADRATIC, "QUADRATIC")):
            def build():
                table = OpenAddressingHash(mode, 101)
                for ip in ips:
                    table.insert(ip)
                return table

            insert = median_ms(lambda: None, lambda _: build())

            probes = []
            table = build()
            hits = 0
            for ip in ips:
                hits += 1 if table.contains(ip, probes) else 0
            assert hits == n
            avg_probes = sum(probes) / len(probes)

            rows.append([n, name, round(insert, 4), round(avg_probes, 3),
                         table.table_size(), table.max_cluster(), hits])
    return rows


def save(name, header, rows):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)
    print("\n" + name)
    print(" | ".join(header))
    for row in rows:
        print(" | ".join(str(x) for x in row))


def plot_chaining(rows):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib tapılmadı: pip install matplotlib")
        return
    figure, axis = plt.subplots(figsize=(8, 5), constrained_layout=True)
    xs = [row[0] for row in rows]
    for index, label in ((1, "insert (ms)"), (2, "find (ms)"), (3, "remove (ms)")):
        axis.plot(xs, [row[index] for row in rows], marker="o", linewidth=2, label=label)
    axis.set_xscale("log")
    axis.set_yscale("log")
    axis.set_title("Separate Chaining (Lab 4 — Kitabxana)", fontsize=13, pad=12)
    axis.set_xlabel("Element sayı", fontsize=11)
    axis.set_ylabel("İcra müddəti (ms)", fontsize=11)
    axis.grid(True, which="both", alpha=0.3)
    axis.legend(frameon=False)
    figure.savefig(os.path.join(OUT, "task1_chaining.png"), dpi=200, facecolor="white")
    plt.close(figure)


def plot_open_addressing(rows):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib tapılmadı: pip install matplotlib")
        return
    figure, axis = plt.subplots(figsize=(8, 5), constrained_layout=True)
    colors = {"LINEAR": "#4C72B0", "QUADRATIC": "#DD8452"}
    for name in ("LINEAR", "QUADRATIC"):
        selected = [row for row in rows if row[1] == name]
        axis.plot([row[0] for row in selected], [row[3] for row in selected],
                  marker="o", linewidth=2, label="%s — orta prob sayı" % name,
                  color=colors[name])
    axis.set_xscale("log")
    axis.set_yscale("log")
    axis.set_title("Open Addressing — prob sayı (Lab 4 — Firewall)", fontsize=13, pad=12)
    axis.set_xlabel("Element sayı", fontsize=11)
    axis.set_ylabel("Orta prob sayı (1 contains üçün)", fontsize=11)
    axis.grid(True, which="both", alpha=0.3)
    axis.legend(frameon=False)
    figure.savefig(os.path.join(OUT, "task2_open_addressing.png"), dpi=200, facecolor="white")
    plt.close(figure)


def main():
    print("Sistem məlumatları (avtomatik):")
    print("OS:", platform.platform())
    print("CPU:", platform.processor() or platform.machine())
    print("Python:", sys.version.split()[0], platform.python_implementation())
    print("CPU cores:", os.cpu_count())

    h1 = ["Element sayı", "insert (ms)", "find (ms)", "remove (ms)",
          "tableSize", "maks zəncir", "dolu xana nisbəti"]
    r1 = bench_chaining()
    save("task1_chaining.csv", h1, r1)
    plot_chaining(r1)

    h2 = ["Element sayı", "rejim", "insert (ms)", "orta prob",
          "tableSize", "maks klaster", "tapılan IP"]
    r2 = bench_open_addressing()
    save("task2_open_addressing.csv", h2, r2)
    plot_open_addressing(r2)


if __name__ == "__main__":
    main()
