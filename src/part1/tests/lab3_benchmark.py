"""Lab 3 (aptek FIFO növbəsi və avtobus dayanacağı prioritet növbəsi) empirik ölçməsi.

İşə salma:  cd src/part1/tests && python lab3_benchmark.py
Nəticələr:  src/part1/test_results/ qovluğunda (CSV + PNG).

Qeyd: lab3 fayllarında növbələr modul səviyyəli `deque` obyektləridir və hər
əməliyyat `print` ilə çıxış verir. Ölçmə zamanı çıxış `io.StringIO`-ya yönləndirilir
və hər təkrardan əvvəl növbələr təmizlənir.
"""

import csv
import io
import os
import platform
import statistics
import sys
import time
from contextlib import redirect_stdout

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lab3"))

import aptek_queue
import buss_queue

SIZES = [100, 1000, 10000]
REPEATS = 5
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "test_results")


def timed(fn):
    start = time.perf_counter()
    with redirect_stdout(io.StringIO()):
        fn()
    return (time.perf_counter() - start) * 1000.0  # ms


def median_ms(reset, run):
    values = []
    for _ in range(REPEATS):
        with redirect_stdout(io.StringIO()):
            reset()
        values.append(timed(run))
    return statistics.median(values)


def reset_aptek():
    aptek_queue.nove.clear()


def reset_buss():
    buss_queue.prioritet_nove.clear()
    buss_queue.normal_nove.clear()


def bench_aptek():
    rows = []
    for n in SIZES:
        reset_aptek()

        def run_add():
            for i in range(n):
                aptek_queue.elave_et("Musteri%d" % i, "Parol")

        add = timed(run_add)

        def reset_full():
            reset_aptek()
            for i in range(n):
                aptek_queue.elave_et("Musteri%d" % i, "Parol")

        def run_serve():
            for _ in range(n):
                aptek_queue.xidmet_et()

        serve = median_ms(reset_full, run_serve)
        rows.append([n, round(add, 4), round(serve, 4)])
    reset_aptek()
    return rows


def bench_buss():
    rows = []
    for n in SIZES:
        reset_buss()

        def run_add():
            for i in range(n):
                buss_queue.elave_et("Sernisin%d" % i, 70 if i % 4 == 0 else 30)

        add = timed(run_add)

        def reset_full():
            reset_buss()
            for i in range(n):
                buss_queue.elave_et("Sernisin%d" % i, 70 if i % 4 == 0 else 30)

        def run_board():
            for _ in range(n):
                buss_queue.avtobusa_min()

        board = median_ms(reset_full, run_board)
        rows.append([n, round(add, 4), round(board, 4)])
    reset_buss()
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


def plot(name, title, xlabel, ylabel, header, rows):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.font_manager as fm
        for font_path in ["/usr/share/fonts/truetype/chinese/NotoSansSC-Regular.ttf",
                          "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
            if os.path.exists(font_path):
                fm.fontManager.addfont(font_path)
        import matplotlib.pyplot as plt
        plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Noto Sans SC"]
        plt.rcParams["axes.unicode_minus"] = False
    except ImportError:
        print("matplotlib tapılmadı: pip install matplotlib")
        return
    figure, axis = plt.subplots(figsize=(8, 5), constrained_layout=True)
    colors = ["#4C72B0", "#DD8452", "#55A868", "#C44E52"]
    xs = [row[0] for row in rows]
    for i in range(1, len(header)):
        axis.plot(xs, [row[i] for row in rows], marker="o", linewidth=2,
                  label=header[i], color=colors[(i - 1) % len(colors)])
    axis.set_xscale("log")
    axis.set_yscale("log")
    axis.set_title(title, fontsize=13, pad=12)
    axis.set_xlabel(xlabel, fontsize=11)
    axis.set_ylabel(ylabel, fontsize=11)
    axis.grid(True, which="both", alpha=0.3)
    axis.legend(frameon=False)
    figure.savefig(os.path.join(OUT, name), dpi=200, facecolor="white")
    plt.close(figure)


def main():
    print("Sistem məlumatları (avtomatik):")
    print("OS:", platform.platform())
    print("CPU:", platform.processor() or platform.machine())
    print("Python:", sys.version.split()[0], platform.python_implementation())
    print("CPU cores:", os.cpu_count())

    h1 = ["Element sayı", "elave_et (ms)", "xidmet_et (ms)"]
    r1 = bench_aptek()
    save("task1_aptek.csv", h1, r1)
    plot("task1_graph.png", "Aptek növbəsi (FIFO Queue)",
         "Element sayı", "İcra müddəti (ms)", h1, r1)

    h2 = ["Element sayı", "elave_et (ms)", "avtobusa_min (ms)"]
    r2 = bench_buss()
    save("task2_busstop.csv", h2, r2)
    plot("task2_graph.png", "Avtobus dayanacağı (prioritetli növbə)",
         "Element sayı", "İcra müddəti (ms)", h2, r2)


if __name__ == "__main__":
    main()
