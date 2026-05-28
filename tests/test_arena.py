"""
Contract tests for the Arena backend.

Visible (you can run these). The grader runs a much larger hidden suite
covering concurrency, fairness, budget, and chaos. Pass these as a sanity
check; they don't guarantee a passing grade.

Assumed surface:
  POST /prompts                  body: { "user_id": str, "text": str } -> 201 { "prompt_id": str }
  GET  /leaderboard?limit=N      -> 200 [{ "prompt_id", "rating", "matches" }, ...]
  GET  /prompts/{id}             -> 200 { "prompt_id", "rating", "matches": [...] }

If your server binds to a different port or path, edit BASE_URL below.
"""

import httpx
import pytest

BASE_URL = "http://localhost:8000"


def test_submit_returns_id():
    r = httpx.post(
        f"{BASE_URL}/prompts",
        json={"user_id": "test_u1", "text": "Be concise."},
        timeout=5.0,
    )
    assert r.status_code == 201
    body = r.json()
    assert "prompt_id" in body and isinstance(body["prompt_id"], str)


def test_per_user_rate_limit():
    """No more than 5 prompts per user per minute."""
    user = "rl_user_1"
    statuses = []
    for i in range(8):
        r = httpx.post(
            f"{BASE_URL}/prompts",
            json={"user_id": user, "text": f"Prompt #{i}"},
            timeout=5.0,
        )
        statuses.append(r.status_code)
    # At least one of the later requests should be rate-limited (429).
    assert 429 in statuses[5:], f"Expected rate limit; got {statuses}"


def test_leaderboard_returns_list():
    r = httpx.get(f"{BASE_URL}/leaderboard?limit=10", timeout=5.0)
    assert r.status_code == 200
    body = r.json()
    assert isinstance(body, list)
    for item in body:
        assert "prompt_id" in item
        assert "rating" in item
        assert isinstance(item["rating"], (int, float))


def test_unknown_prompt_404s():
    r = httpx.get(f"{BASE_URL}/prompts/does-not-exist", timeout=5.0)
    assert r.status_code == 404
