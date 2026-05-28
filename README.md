# Prompt Benchmarking Arena

## Overview

Every team building with LLMs eventually realizes the same thing: you can't tell which prompt is better by squinting at examples. You need to run them head-to-head against the same inputs, score the outputs, and watch a ranking shake out over many comparisons. This is the category of products that includes Chatbot Arena, Copilot Arena, and a growing number of internal eval platforms at every AI lab. The systems problem is much less about LLM calls (those are easy) and much more about scheduling: 10 concurrent slots, 200 prompts wanting to fight, a budget that can't be blown, fairness so no single prompt or user is starved.

You're going to build the backend for one. Submit prompts. The system picks pairs, runs both against the same task, an LLM judges, ratings update. A leaderboard reflects the current best. All under hard production constraints (rate limit, budget, fairness across users) that make the systems decisions matter.

## Problem Statement

Build the backend for a continuous prompt-vs-prompt competition. Users submit prompts. The system runs an endless stream of head-to-head matches against shared test tasks. Each match: pick two prompts, run both against the same task, an LLM judges, ELO ratings update. Live leaderboard. All under hard rate, cost, and fairness constraints.

## Getting Started

### Prerequisites
- Python 3.11+

### Setup
Dependencies are installed automatically when you initialize the assessment with the Litmus CLI. You're ready to start coding.

What's in the workspace:
- `judge_stub.py` — a stubbed judge that takes two outputs + a task and returns a winner. Returns realistic outputs (~30% draws, occasional refusals, latency 5-15s per call).
- `contestant_stub.py` — a stubbed contestant runner. Given a prompt + a task input, returns model output text. Simulates real latency and the occasional refusal.
- `data/tasks.json` — pool of test tasks. Each match picks a task and runs both prompts against it.
- `data/seed_prompts.json` — 25 seed prompts to bootstrap the pool. The grader will also POST many more via the API during scoring.
- `tests/test_arena.py` — contract tests for the API surface. Run these as you build.

## Requirements

1. Expose an HTTP API:
   - `POST /prompts` body `{ "user_id": str, "text": str }` — submit a prompt. Returns `{ "prompt_id": str }`. Per-user submission rate limit must be enforced (no more than 5 prompts per user per minute).
   - `GET /leaderboard?limit=N` — return current top N prompts by rating, with name and rating and match count.
   - `GET /prompts/{id}` — full record including match history.
   - `GET /matches/{id}` — full match record including both outputs, judge's pick, and task used.
2. Implement a match scheduler that runs continuously, picking pairs of prompts and queuing matches. The scheduler must enforce: max 10 matches in flight at any moment, regardless of submission volume.
3. ELO updates must be atomic and converge correctly under concurrency. If five matches involving prompt X complete at roughly the same time, the final rating must equal the rating computed by applying the five updates sequentially. No lost updates.
4. The judge LLM has a per-call cost (judge_stub reports it). The system must respect a daily budget cap of `$50.00`. The grader will run the system for a simulated long duration; you must not exceed the daily budget. Tracking is your responsibility.
5. Pairing must be skill-aware. A 1500-rated prompt should not be matched against a 1000-rated prompt — there's nothing to learn from the result. Pair prompts within some rating window. Newer prompts (low match count) get matched faster to converge their rating.
6. Fairness across users matters. If user A submits 1 prompt and user B submits 50, user A's prompt must not be starved indefinitely. Document your fairness policy in code; the grader will measure starvation.
7. Mid-match failure handling: when `judge_stub` returns an error or times out, the match must be retried up to 2 times, then marked invalid (no rating change). Costs from invalid matches still count against the budget.

## Examples

**Example 1: Submit + see in leaderboard**
```
POST /prompts  { "user_id": "u1", "text": "Summarize the following article in 3 bullets..." }
  -> 201 { "prompt_id": "p-abc123" }

(over time, scheduler matches it against other prompts, ratings update)

GET /leaderboard?limit=10
  -> 200 [{ "prompt_id": "p-abc123", "rating": 1542, "matches": 27 }, ...]
```

**Example 2: Concurrent rating updates**
```
Prompt X has rating 1500.
Five matches involving X complete at nearly the same time.
Sequential updates would yield rating 1573.
After all five updates land in your system: rating is 1573 (within 1 ELO point — no lost updates).
```

**Example 3: Budget enforcement**
```
Submit 500 prompts.
System runs for a simulated 24 hours.
Total judge cost across all matches: <= $50.00.
If a match would exceed the budget, it is not scheduled; matches in progress complete.
```

## Submission Guidelines

### What to Submit
- All source code (server, scheduler, ratings, anything else you build).
- Any migration scripts or SQL needed to bootstrap the on-disk store.

### How to Submit
```bash
litmus submit
```
