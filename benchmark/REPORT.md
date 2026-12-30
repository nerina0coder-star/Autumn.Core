# HTML generation benchmark report

## Summary

- **New data on every call:** Jinja2 had the fastest repeat render on Normal and Beefy. On Potato, Autumn with partial cache edged it.
- **Autumn partial cache against full rebuild:** repeat renders took about half the time on Potato, and about 30–40% less on Normal and Beefy.
- **Unchanged input:** Autumn returns its stored output in about 0.5 µs at every size.
- **First render:** Jinja2 pays for compiling. It was the slowest on Potato, second slowest on Normal (just ahead of dominate), and fastest on Beefy.
- **Memory:** Autumn's caching keeps the tag tree alive, about 6.6–7 MB on Beefy, against 14 KB for Jinja2's template.

## How it was measured

Python 3.12.3; pyhtml 1.3.2, Jinja2 3.1.6, yattag 1.16.1, airium 0.3.2, dominate 3.1.0, autumn-core 1.5.1.

| Size | Page |
|---|---|
| Potato | A card with a heading and a paragraph |
| Normal | A page with a nav bar and a 50-row table |
| Beefy | 1,000 cards, each with a 5-item list |

- **Compile/setup:** compiling the Jinja2 template, or building Autumn's persistent tree. A dash means there is no separate step.
- **First render:** setup plus one render.
- **Repeat:** a render after setup, alternating between two datasets. “Autumn: unchanged input” gets the same data each time.
- **Held:** memory still allocated after setup and one render. **Render peak:** extra memory needed during the next render.

Speed figures are medians of 7 repeats. Memory is Python heap use from `tracemalloc`. Every path’s HTML was checked against Jinja2’s, ignoring whitespace, including after the data changed.

## Speed (ms)

### Potato

| Path | Compile/setup | First render | Repeat |
|---|---:|---:|---:|
| Jinja2 | 0.244 | 0.245 | 0.0057 |
| pyhtml | — | 0.009 | 0.0081 |
| yattag | — | 0.019 | 0.0139 |
| airium | — | 0.034 | 0.0315 |
| dominate | — | 0.021 | 0.0175 |
| Autumn: full rebuild | — | 0.011 | 0.0103 |
| Autumn: partial cache | 0.005 | 0.012 | 0.0051 |
| Autumn: unchanged input | 0.008 | 0.019 | 0.0005 |

### Normal

| Path | Compile/setup | First render | Repeat |
|---|---:|---:|---:|
| Jinja2 | 1.131 | 1.194 | 0.0592 |
| pyhtml | — | 0.586 | 0.5649 |
| yattag | — | 0.295 | 0.2844 |
| airium | — | 0.642 | 0.6235 |
| dominate | — | 1.199 | 1.1906 |
| Autumn: full rebuild | — | 0.740 | 0.7296 |
| Autumn: partial cache | 0.278 | 0.816 | 0.4313 |
| Autumn: unchanged input | 0.439 | 0.901 | 0.0005 |

### Beefy

| Path | Compile/setup | First render | Repeat |
|---|---:|---:|---:|
| Jinja2 | 0.899 | 6.059 | 4.9114 |
| pyhtml | — | 95.184 | 95.7022 |
| yattag | — | 14.370 | 14.3812 |
| airium | — | 114.290 | 113.6641 |
| dominate | — | 54.970 | 55.2610 |
| Autumn: full rebuild | — | 36.026 | 35.1401 |
| Autumn: partial cache | 11.637 | 36.107 | 24.0410 |
| Autumn: unchanged input | 20.059 | 44.652 | 0.0005 |

## Memory (KB)

### Potato

| Path | Held | Render peak |
|---|---:|---:|
| Jinja2 | 8.2 | 3.6 |
| pyhtml | 0.0 | 2.5 |
| yattag | 0.0 | 8.6 |
| airium | 0.0 | 13.8 |
| dominate | 0.0 | 4.2 |
| Autumn: full rebuild | 0.0 | 5.6 |
| Autumn: partial cache | 2.4 | 3.4 |
| Autumn: unchanged input | 2.4 | 0.9 |

### Normal

| Path | Held | Render peak |
|---|---:|---:|
| Jinja2 | 16.8 | 25.4 |
| pyhtml | 0.0 | 92.9 |
| yattag | 0.0 | 47.1 |
| airium | 0.0 | 75.4 |
| dominate | 0.0 | 149.6 |
| Autumn: full rebuild | 0.0 | 183.3 |
| Autumn: partial cache | 155.5 | 26.6 |
| Autumn: unchanged input | 159.8 | 0.9 |

### Beefy

| Path | Held | Render peak |
|---|---:|---:|
| Jinja2 | 14.0 | 1,573.0 |
| pyhtml | 0.0 | 4,243.5 |
| yattag | 0.0 | 1,626.9 |
| airium | 0.0 | 819.4 |
| dominate | 0.0 | 6,167.9 |
| Autumn: full rebuild | 0.0 | 7,655.9 |
| Autumn: partial cache | 6,766.5 | 834.6 |
| Autumn: unchanged input | 7,204.2 | 0.9 |

## Reading the results

Autumn is one library shown along three paths. The unchanged-input row skips rendering because nothing needs rendering, so compare it with the others only for content that stays the same.

Partial cache updates the data tags in an existing tree. It saves time on repeat renders, but the tree stays in memory, and on Normal and Beefy the first render was no faster than a full rebuild.

## Limits

- One machine and one Python version. Timings moved between earlier sessions, so treat small gaps as ties.
- Library import time is not included.
- The partial-cache path assumes the page keeps the same shape (same number of rows or cards).
- airium needs manual `escape()` calls, and pyhtml indents its output.

## Run it

```bash
pip install ".[benchmark]"
python run_potato.py
python run_normal.py
python run_beefy.py
```

Each script saves its figures to `results/`.
