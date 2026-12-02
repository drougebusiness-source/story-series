"""Counting the audience's vote from an episode's comments.

Rules (shown to viewers on the pinned "How this works" post):
- A vote is the first standalone A, B or C in a comment ("A", "b!", "Option C", "A because..."), or, when the
  episode names its options with one word each (`choice.words`, owner 2026-12-02: "Comment one word"), the
  first of those words in the comment ("trash", "SHOWER!!", "definitely shower").
- One vote per account: the latest one counts. The series' own account is ignored.
- Only comments made before voting closes count (noon Central the day before the next episode, see schedule.py;
  older episodes without a close time use 24 h).
- Most votes wins. No votes or a tie -> the story (the AI) chooses, and the next episode says so.
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta

LEAD = re.compile(r"option\s+([abc])\b|([abc])(?=\s*$|[^\w\s'])", re.I)   # "b", "a!", "option c because..."
INSIDE = re.compile(r"(?<![A-Za-z0-9])([ABC])(?![A-Za-z0-9'])")     # capital letter later: "going with B"
WINDOW = timedelta(hours=24)


def vote_words(choice: dict) -> dict[str, str]:
    """letter -> the option's one-word name (upper case), only when every option has one."""
    words = {k: str(v).strip().upper() for k, v in (choice.get("words") or {}).items() if str(v).strip()}
    return words if words and set(words) == set(choice.get("options") or {}) else {}


def call_line(choice: dict) -> str:
    """What viewers type: "TRASH or SHOWER" for a word vote, else "A or B"."""
    words = vote_words(choice)
    return " or ".join(words[k] for k in choice["options"]) if words else " or ".join(choice["options"])


def check_words(choice: dict) -> list[str]:
    """Problems with an episode's vote words (the quality gate shows them)."""
    raw = choice.get("words") or {}
    if not raw:
        return []
    out = []
    if set(raw) != set(choice.get("options") or {}):
        out.append("choice.words needs exactly one word for each option letter")
    vals = [str(v).strip().upper() for v in raw.values()]
    if any(len(v.split()) != 1 or not re.fullmatch(r"[A-Z0-9'-]+", v) for v in vals):
        out.append("each vote word must be ONE plain word (letters, no spaces)")
    if len(set(vals)) != len(vals):
        out.append("the vote words must all be different")
    if any(v in ("A", "B", "C") for v in vals):
        out.append("a vote word can't be a bare letter")
    return out


def parse_vote(text: str, options: list[str], words: dict | None = None) -> str | None:
    """A letter at the start counts in any case; later in the comment only a capital counts (a lowercase "a"
    mid-sentence is the word "a"). With option words, the first option word anywhere counts too (any case)."""
    t = (text or "").strip()
    if words:
        hits = [(m.start(), k) for k, w in words.items() if k in options
                for m in [re.search(rf"(?<![A-Za-z0-9]){re.escape(w)}(?![A-Za-z0-9])", t, re.I)] if m]
        if hits:
            return min(hits)[1]
    m = LEAD.match(t)
    if m and (m.group(1) or m.group(2)).upper() in options:
        return (m.group(1) or m.group(2)).upper()
    for m in INSIDE.finditer(t):
        if m.group(1) in options:
            return m.group(1)
    return None


def _ts(s: str) -> datetime:
    return datetime.strptime(s.replace("Z", "+0000"), "%Y-%m-%dT%H:%M:%S%z")


def tally(comments: list[dict], options: list[str], posted_at: str, own_username: str = "",
          close_at: str = "", words: dict | None = None) -> dict:
    """comments: Instagram comment objects with text, timestamp and username."""
    start = _ts(posted_at)
    end = _ts(close_at) if close_at else start + WINDOW
    latest: dict[str, tuple[datetime, str]] = {}
    for c in comments:
        user = (c.get("username") or c.get("from", {}).get("username") or c.get("id", "")).lower()
        if own_username and user == own_username.lower():
            continue
        when = _ts(c["timestamp"])
        if not (start <= when <= end):
            continue
        v = parse_vote(c.get("text", ""), options, words)
        if v and (user not in latest or when >= latest[user][0]):
            latest[user] = (when, v)
    counts = {o: 0 for o in options}
    voters: dict[str, list[str]] = {o: [] for o in options}
    for user, (_, v) in latest.items():
        counts[v] += 1
        voters[v].append(user)
    total = sum(counts.values())
    top = max(counts.values()) if total else 0
    leaders = [o for o, n in counts.items() if n == top]
    winner = leaders[0] if total and len(leaders) == 1 else None
    return {"counts": counts, "total": total, "winner": winner,
            "share": round(100 * top / total) if winner else 0, "voters": voters}
