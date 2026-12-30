"""Checks the output, runs both benchmarks and saves the results."""
import json
import platform
from importlib.metadata import version
from pathlib import Path

from . import memory, speed
from .check import canonical

RESULTS = Path(__file__).resolve().parent.parent / "results"
PACKAGES = ("pyhtml", "Jinja2", "yattag", "airium", "dominate", "autumn-core")


def verify(case):
    reference = case.jinja_prepare(case.DATA_A)
    for label, (prepare, render, changes) in case.PATHS.items():
        renderer = prepare(case.DATA_A) if prepare else render
        for data in (case.DATA_A, case.DATA_B, case.DATA_A):
            expected = data if changes else case.DATA_A
            if canonical(renderer(data)) != canonical(reference(expected)):
                raise AssertionError(f"{label}: HTML does not match")


def main(name, case):
    verify(case)
    rows = {}
    for label, path in case.PATHS.items():
        rows[label] = {**speed.measure(*path, case.DATA_A, case.DATA_B),
                       **memory.measure(*path, case.DATA_A, case.DATA_B)}
    RESULTS.mkdir(exist_ok=True)
    meta = {"python": platform.python_version(),
            "packages": {p: version(p) for p in PACKAGES}}
    (RESULTS / f"{name}.json").write_text(json.dumps({"meta": meta, "rows": rows}, indent=2))

    print(f"\n=== {name} ===")
    print(f"{'path':<25}{'setup ms':>10}{'first ms':>10}{'repeat ms':>11}"
          f"{'held KB':>10}{'peak KB':>10}")
    for label, r in rows.items():
        setup = "-" if r["setup"] is None else f"{r['setup'] * 1e3:.3f}"
        print(f"{label:<25}{setup:>10}{r['first'] * 1e3:>10.3f}{r['repeat'] * 1e3:>11.4f}"
              f"{r['retained'] / 1024:>10.1f}{r['peak'] / 1024:>10.1f}")
