"""Benchmark of substring search algorithms on two article files.

Usage:  python benchmark.py [directory_with_articles]
"""

import sys
import timeit
from pathlib import Path

from search_algorithms import ALGORITHMS

ENCODING = "cp1251"   # the articles are stored in windows-1251, not UTF-8
REPEAT = 5            # number of measurement series
NUMBER = 20           # calls per series

# patterns per file: (existing, fabricated)
PATTERNS = {
    "стаття_1.txt": (
        "жадібний алгоритм",                       # actually present in the text
        "квантова заплутаність нейромереж",        # fabricated
    ),
    "стаття_2.txt": (
        "розгорнутий зв",                          # actually present in the text
        "генетичний компілятор блокчейну",         # fabricated
    ),
}


def read_text(path: Path) -> str:
    return path.read_text(encoding=ENCODING)


def measure(func, text: str, pattern: str) -> float:
    """Minimum time of a single call, in seconds.

    The minimum of several series is more robust against scheduler noise
    than the mean.
    """
    timer = timeit.Timer(lambda: func(text, pattern))
    return min(timer.repeat(repeat=REPEAT, number=NUMBER)) / NUMBER


def format_row(name: str, seconds: float, best: float) -> str:
    ratio = seconds / best
    mark = "  <-- найшвидший" if abs(ratio - 1.0) < 1e-12 else f"  (x{ratio:.2f})"
    return f"  {name:<20} {seconds * 1000:>9.4f} мс{mark}"


def main() -> None:
    base_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
    totals = {name: 0.0 for name in ALGORITHMS}
    summary = {}

    for filename, (existing, fake) in PATTERNS.items():
        path = base_dir / filename
        if not path.exists():
            print(f"[!] Файл не знайдено: {path}")
            continue

        text = read_text(path)
        print(f"\n=== {filename} (довжина тексту: {len(text)} символів) ===")

        file_totals = {name: 0.0 for name in ALGORITHMS}

        for label, pattern in (("існуючий", existing), ("вигаданий", fake)):
            print(f"\n Підрядок ({label}): {pattern!r}")
            results = {}
            position = -1
            for name, func in ALGORITHMS.items():
                found_at = func(text, pattern)
                position = found_at
                results[name] = measure(func, text, pattern)
                file_totals[name] += results[name]
                totals[name] += results[name]
                # sanity check: all three must agree on presence/absence
                assert (found_at != -1) == (label == "існуючий"), \
                    f"{name}: неочікуваний результат пошуку ({found_at})"

            best = min(results.values())
            for name, seconds in sorted(results.items(), key=lambda kv: kv[1]):
                print(format_row(name, seconds, best))
            print(f"  {'позиція входження':<20} {position}")

        winner = min(file_totals, key=file_totals.get)
        summary[filename] = (winner, file_totals)
        print(f"\n >>> Найшвидший для {filename}: {winner}")

    print("\n" + "=" * 60)
    print("ПІДСУМОК (сума часу по обох текстах і обох типах підрядків)")
    best_total = min(totals.values())
    for name, seconds in sorted(totals.items(), key=lambda kv: kv[1]):
        print(format_row(name, seconds, best_total))
    print(f"\n >>> Найшвидший алгоритм у цілому: {min(totals, key=totals.get)}")


if __name__ == "__main__":
    main()
