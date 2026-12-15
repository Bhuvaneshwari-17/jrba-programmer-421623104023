"""Time x in list, binary_search and x in set for growing n."""
import random
import time

from algorithms import binary_search

LOOKUPS = 500


def timed(func):
    start = time.perf_counter()
    func()
    return time.perf_counter() - start


def main():
    print(f"{'n':>10} {'x in list (s)':>15} {'binary_search (s)':>18} {'x in set (s)':>14}")
    for n in (1_000, 10_000, 100_000, 1_000_000):
        items = list(range(n))
        as_set = set(items)
        targets = [random.randrange(n) for _ in range(LOOKUPS)]
        t_list = timed(lambda: [x in items for x in targets])
        t_bin = timed(lambda: [binary_search(items, x) for x in targets])
        t_set = timed(lambda: [x in as_set for x in targets])
        print(f"{n:>10} {t_list:>15.6f} {t_bin:>18.6f} {t_set:>14.6f}")


if __name__ == "__main__":
    main()
