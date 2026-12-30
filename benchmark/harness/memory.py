"""Python heap use, measured with tracemalloc."""
import gc
import tracemalloc


def measure(prepare, render, changes, a, b):
    (prepare(a) if prepare else render)(a)  # warm up one-off caches
    gc.collect()
    tracemalloc.start()
    renderer = prepare(a) if prepare else render
    renderer(a)
    gc.collect()
    retained = tracemalloc.get_traced_memory()[0]
    tracemalloc.reset_peak()
    renderer(b if changes else a)
    peak = tracemalloc.get_traced_memory()[1] - retained
    tracemalloc.stop()
    return {"retained": retained, "peak": peak}
