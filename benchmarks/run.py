"""Simple deterministic throughput measurement (no network, no model)."""

from __future__ import annotations

import statistics
import time

import quran

QUERIES = [
    "Is eating pork permissible?",
    "Is gambling permissible?",
    "Is it permissible to work for a conventional bank?",
    "I am writing an article about gambling.",
    "Is it permissible to use alcohol-based hand sanitiser?",
    "Is it permissible to develop software for a gambling platform?",
    "I was forced to eat pork.",
    "Is music permissible?",
]


def run(iterations: int = 20) -> None:
    checker = quran.PORK()
    checker.configure(cache_enabled=False)
    samples: list[float] = []
    for _ in range(iterations):
        started = time.perf_counter()
        for query in QUERIES:
            checker.check(query, verbosity=0)
        samples.append(time.perf_counter() - started)

    per_batch = statistics.median(samples)
    per_query = per_batch / len(QUERIES)
    print(f"queries: {len(QUERIES)}  iterations: {iterations}")
    print(f"median batch: {per_batch * 1000:.1f} ms")
    print(f"median per query: {per_query * 1000:.2f} ms")
    print(f"throughput: {1 / per_query:.0f} queries/s")


if __name__ == "__main__":
    run()
