"""Run from the checkout with python -m benchmarks.evaluate."""

import statistics
import time
import tracemalloc
from pathlib import Path

from eightseven22.assurance import review

root = Path(__file__).resolve().parents[1] / "fixtures"
expected = {("positive/settings.py", 1)}
times = []
tracemalloc.start()
for _ in range(30):
    start = time.perf_counter_ns()
    result = review(root)
    times.append((time.perf_counter_ns() - start) / 1e6)
    detected = {
        (f["path"], f["line"]) for f in result["findings"] if f["rule"] == "8722-DEBUG"
    }
    assert detected == expected and len(result["inventory"]) == 2
print(
    f"DEBUG: TP=1 TN=1 FP=0 FN=0; median {statistics.median(times):.2f} ms; "
    f"peak Python allocations {tracemalloc.get_traced_memory()[1]} bytes over 30 runs"
)
