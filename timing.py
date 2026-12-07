"""Headless timing utilities for algorithm step generators (no GUI drawing)."""

import time


def _clone_arg(arg):
    """Shallow-copy standard container inputs so timed runs remain isolated."""
    if isinstance(arg, list):
        return list(arg)
    if isinstance(arg, dict):
        copied = dict(arg)
        if "edges" in copied and isinstance(copied["edges"], list):
            copied["edges"] = list(copied["edges"])
        return copied
    return arg


def run_headless(algo_fn, *args, counters=None):
    """Run an algorithm generator to completion without drawing and return (result, counters)."""
    active_counters = dict(counters) if counters is not None else {"operations": 0}
    result = None
    for event in algo_fn(*args, active_counters):
        if isinstance(event, tuple) and event and event[0] == "done":
            result = event[1]
    return result, active_counters


def measure_runtime(algo_fn, *args, runs=5, initial_counters=None):
    """Measure average runtime of an algorithm generator over multiple headless runs.

    Args:
        algo_fn: Generator function accepting (*args, counters).
        *args: Positional inputs before counters (e.g. (arr,) or (graph, source)).
        runs: Number of repeated runs to average (must be >= 1).
        initial_counters: Optional template dict for counters reset on each run.

    Returns:
        dict: Timing summary containing avg_seconds, avg_ms, min_ms, max_ms,
              runs, result, and counters from the final run.
    """
    if not isinstance(runs, int) or isinstance(runs, bool) or runs < 1:
        raise ValueError("runs must be an integer >= 1.")

    template = dict(initial_counters) if initial_counters is not None else {"operations": 0}
    durations = []
    last_result = None
    last_counters = None

    for _ in range(runs):
        run_args = tuple(_clone_arg(arg) for arg in args)
        run_counters = dict(template)

        start = time.perf_counter()
        last_result, last_counters = run_headless(algo_fn, *run_args, counters=run_counters)
        elapsed = time.perf_counter() - start
        durations.append(elapsed)

    avg_seconds = sum(durations) / runs
    return {
        "avg_seconds": avg_seconds,
        "avg_ms": avg_seconds * 1000.0,
        "min_ms": min(durations) * 1000.0,
        "max_ms": max(durations) * 1000.0,
        "runs": runs,
        "result": last_result,
        "counters": last_counters,
    }
