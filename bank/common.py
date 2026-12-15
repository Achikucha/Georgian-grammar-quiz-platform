"""Helpers shared by the question generators."""
import random

VOWELS = set("აეიოუ")


def rng(name):
    """Deterministic RNG per topic, so generated questions are stable across restarts."""
    return random.Random(name)


def wrong_from(r, answer, candidates, k=3):
    """Pick k distinct wrong answers from candidates (never the answer itself)."""
    seen, pool = {answer}, []
    for c in candidates:
        if c and c not in seen:
            seen.add(c)
            pool.append(c)
    if len(pool) < k:
        raise ValueError(f"too few distractors for {answer!r}: {pool}")
    return r.sample(pool, k)


def near_numbers(r, n, lo=1):
    """Wrong numeric answers close to n."""
    return wrong_from(r, str(n), [str(n + d) for d in (1, -1, 2, -2, 3) if n + d >= lo])
