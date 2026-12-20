"""Lab 2 (Playlist, UndoStack, PrintQueue) struktur əməliyyatlarının empirik ölçməsi.

İşə salma:  cd src/part1/tests && python lab2_benchmark.py
Nəticələr:  src/part1/test_results/ qovluğunda (CSV + PNG).
"""

import csv
import os
import platform
import statistics
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lab2"))

from playlist import Playlist
from undo_stack import UndoStack
from print_queue import JobQueue

SIZES = [100, 1000, 10000]
REPEATS = 5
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


def bench_playlist():
    rows = []
    for n in SIZES:
        # addSong: N əməliyyatın ümumi vaxtı (sona əlavə — O(1))
        add = median_ms(Playlist,
                        lambda pl: [pl.addSong(i, "Mahni%d" % i, "Ifaçi", "3:30") for i in range(n)])

        def build():
            pl = Playlist()
            for i in range(n):
                pl.addSong(i, "Mahni%d" % i, "Ifaçi", "3:30")
            return pl

        # searchSong: ən pis hal (sonuncu element), 1 əməliyyat üçün orta vaxt
        pl = build()
        rounds = 50
        search = timed(lambda: [pl.searchSong(n - 1) for _ in range(rounds)]) / rounds

        # deleteSong: ən pis hal (sonuncu element), silinəcək yerə yenidən əlavə olunur
        deletes = []
        for _ in range(rounds):
            deletes.append(timed(lambda: pl.deleteSong(n - 1)))
            pl.addSong(n - 1, "x", "A", "3:30")
        rows.append([n, round(add, 4), round(search, 6), round(statistics.median(deletes), 6)])
    return rows


def bench_stack():
    rows = []
    for n in SIZES:
        push = median_ms(UndoStack, lambda s: [s.pushAction(i, "emeliyyat") for i in range(n)])

        def build():
            s = UndoStack()
            for i in range(n):
                s.pushAction(i, "emeliyyat")
            return s

        pop = median_ms(build, lambda s: [s.undoAction() for _ in range(n)])
        rows.append([n, round(push, 4), round(pop, 4)])
    return rows


def bench_queue():
    rows = []
    for n in SIZES:
        submit = median_ms(JobQueue, lambda q: [q.submit(i, "Telebe", 5) for i in range(n)])

        def build():
            q = JobQueue()
            for i in range(n):
                q.submit(i, "Telebe", 5)
            return q

        process = median_ms(build, lambda q: [q.process() for _ in range(n)])
        front = median_ms(build, lambda q: [q.front() for _ in range(n)])
        rows.append([n, round(submit, 4), round(process, 4), round(front, 4)])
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
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib tapılmadı: pip install matplotlib")
        return
    figure, axis = plt.subplots(figsize=(8, 5), constrained_layout=True)
    xs = [row[0] for row in rows]
    for i in range(1, len(header)):
        axis.plot(xs, [row[i] for row in rows], marker="o", linewidth=2,
                  label=header[i])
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

    h1 = ["Element sayı", "addSong (ms)", "searchSong (ms)", "deleteSong (ms)"]
    r1 = bench_playlist()
    save("task1_playlist.csv", h1, r1)
    plot("task1_graph.png", "Playlist (LinkedList)",
         "Element sayı", "İcra müddəti (ms)", h1, r1)

    h2 = ["Əməliyyat sayı", "pushAction (ms)", "undoAction (ms)"]
    r2 = bench_stack()
    save("task2_stack.csv", h2, r2)
    plot("task2_graph.png", "Undo History (Stack)",
         "Əməliyyat sayı", "İcra müddəti (ms)", h2, r2)

    h3 = ["Element sayı", "submit (ms)", "process (ms)", "front (ms)"]
    r3 = bench_queue()
    save("task3_queue.csv", h3, r3)
    plot("task3_graph.png", "Print Queue (Queue)",
         "Element sayı", "İcra müddəti (ms)", h3, r3)


if __name__ == "__main__":
    main()
