"""Setup (compile) time, first render and repeat render."""
import itertools
import statistics
import timeit


def _median(func, number, repeat=7):
    return statistics.median(timeit.Timer(func).repeat(repeat, number)) / number


def measure(prepare, render, changes, a, b):
    result = {"setup": None}
    if prepare:
        result["setup"] = _median(lambda: prepare(a), 1)
        result["first"] = _median(lambda: prepare(a)(a), 1)
        render = prepare(a)
    else:
        result["first"] = _median(lambda: render(a), 1)
    inputs = itertools.cycle([b, a] if changes else [a])

    def once():
        render(next(inputs))

    number, _ = timeit.Timer(once).autorange()
    result["repeat"] = _median(once, number + number % 2)
    return result
