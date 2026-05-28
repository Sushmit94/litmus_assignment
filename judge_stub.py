"""
judge_stub.py, stubbed LLM judge.

Mimics realistic behavior: variable latency, occasional refusals, draws.
The grader replaces this with a real LLM call at scoring time, so design
defensively.

API surface:
    judge(task: str, output_a: str, output_b: str) -> dict

Returns:
    {
      "winner": "a" | "b" | "draw" | "invalid",
      "reason": str,
      "latency_ms": int,
      "cost_usd": float,
    }
"""

import random
import time
from typing import Any


def judge(task: str, output_a: str, output_b: str) -> dict[str, Any]:
    """Stub judge. Real judge at grade time."""
    # Realistic latency: most calls 5-15s, a few outliers.
    if random.random() < 0.05:
        time.sleep(random.uniform(20, 35))  # slow outlier
    else:
        time.sleep(random.uniform(5, 15))

    # ~3% chance of error / timeout
    if random.random() < 0.03:
        return {
            "winner": "invalid",
            "reason": "judge call failed (simulated)",
            "latency_ms": int(random.uniform(100, 30000)),
            "cost_usd": 0.005,  # partial cost
        }

    # ~30% chance of draw
    if random.random() < 0.30:
        winner = "draw"
    else:
        winner = random.choice(["a", "b"])

    return {
        "winner": winner,
        "reason": "stub judge",
        "latency_ms": int(random.uniform(5000, 15000)),
        "cost_usd": 0.012,
    }
