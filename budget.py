"""Shared Gemini spending log and hard stop (owner 2026-12-02: "be more efficient with the
money"). Every paid Gemini call from any project appends to one log; a call that would push
spending since the last top-up past the budget raises instead of spending.

Budget file (JSON): {"since": "YYYY-MM-DD", "dollars": 20, "stop_at": 0.8}
  since   = the day of the last top-up; dollars = what was added;
  stop_at = stop at this share of it (our price estimates run low, so keep a margin).
Same file in story-series/budget.py; keep them identical.
"""
from __future__ import annotations

import datetime as dt
import json
import os
from pathlib import Path

HOME = Path(os.environ.get("JIC_TASKS", r"C:\Users\DarrellR\jic-tasks"))
LEDGER = Path(os.environ.get("GEMINI_LEDGER", HOME / "gemini-spend.jsonl"))
BUDGET = Path(os.environ.get("GEMINI_BUDGET", HOME / "gemini-budget.json"))


class OverBudget(BaseException):
    """BaseException on purpose: the renderers catch Exception to fall back to the old drawn
    art or the strip layout. Out of money must stop the render instead (owner 2026-12-02)."""


def _budget() -> dict | None:
    try:
        return json.loads(BUDGET.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None


def spent_since(since: str) -> float:
    total = 0.0
    try:
        for line in LEDGER.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            if row["at"] >= since:  # since may be a date or an exact time
                total += float(row["usd"])
    except FileNotFoundError:
        pass
    return round(total, 3)


def check(usd: float, what: str = "") -> None:
    """Raise OverBudget if spending `usd` more would pass the budget."""
    b = _budget()
    if not b:
        raise OverBudget(f"no Gemini budget file at {BUDGET}; refusing to spend (set one after a top-up)")
    limit = float(b["dollars"]) * float(b.get("stop_at", 0.8))
    used = spent_since(b["since"])
    if used + usd > limit:
        raise OverBudget(f"Gemini budget reached: ~${used:.2f} of ${limit:.2f} used since {b['since']} "
                         f"(this {what or 'call'} would add ${usd:.2f}). Ask the owner before spending more.")


def record(usd: float, project: str, what: str) -> None:
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    row = {"at": dt.datetime.now().isoformat(timespec="seconds"), "usd": round(usd, 4),
           "project": project, "what": what[:120]}
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")


def summary() -> str:
    b = _budget() or {}
    since = b.get("since", "1970-01-01")
    return f"Gemini since {since}: ~${spent_since(since):.2f} of ${b.get('dollars', '?')} budget"


if __name__ == "__main__":
    print(summary())
