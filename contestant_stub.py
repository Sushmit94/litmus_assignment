"""
contestant_stub.py, runs a contestant prompt against a task input.

The grader replaces this with a real LLM call at scoring time.

API surface:
    run(prompt: str, task_input: str) -> dict
"""

import random
import time
from typing import Any


def run(prompt: str, task_input: str) -> dict[str, Any]:
    """Stub contestant. Real model at grade time."""
    # Latency: 2-8s, occasional outlier.
    if random.random() < 0.05:
        time.sleep(random.uniform(12, 20))
    else:
        time.sleep(random.uniform(2, 8))

    # ~2% chance of refusal / error
    if random.random() < 0.02:
        return {
            "output": "",
            "refused": True,
            "latency_ms": int(random.uniform(500, 5000)),
            "cost_usd": 0.002,
        }

    return {
        "output": f"(stub output for: {task_input[:60]}...)",
        "refused": False,
        "latency_ms": int(random.uniform(2000, 8000)),
        "cost_usd": 0.004,
    }
