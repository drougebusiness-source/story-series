"""One-word votes and the running stat (owner 2026-12-02, from the Milton reel)."""
from PIL import ImageDraw

from stories import reel, votes
from stories.__main__ import cartoon_caption
from stories.series import Series

CHOICE = {"question": "What does Milton do first?", "options": {"A": "Take a shower", "B": "Take out the trash"},
          "words": {"A": "shower", "B": "Trash"}, "notes": {"B": "46 cans. He counted."}}
OPTS = ["A", "B"]


def test_words_count_in_any_case_and_letters_still_work():
    w = votes.vote_words(CHOICE)
    assert w == {"A": "SHOWER", "B": "TRASH"}
    assert votes.parse_vote("TRASH!!", OPTS, w) == "B"
    assert votes.parse_vote("definitely shower, he smells", OPTS, w) == "A"
    assert votes.parse_vote("trash then shower", OPTS, w) == "B"       # the first word named wins
    assert votes.parse_vote("B", OPTS, w) == "B"                        # letters still count
    assert votes.parse_vote("showering is overrated", OPTS, w) is None  # a whole word only


def test_tally_with_words():
    c = [{"username": "u1", "text": "trash", "timestamp": "2026-12-02T20:00:00+0000"},
         {"username": "u2", "text": "Shower", "timestamp": "2026-12-02T20:01:00+0000"},
         {"username": "u3", "text": "TRASH", "timestamp": "2026-12-02T20:02:00+0000"}]
    r = votes.tally(c, OPTS, "2026-12-02T19:00:00+0000", words=votes.vote_words(CHOICE))
    assert r["counts"] == {"A": 1, "B": 2} and r["winner"] == "B"


def test_call_line_and_word_checks():
    assert votes.call_line(CHOICE) == "SHOWER or TRASH"
    assert votes.call_line({"options": {"A": "x", "B": "y"}}) == "A or B"
    assert votes.check_words(CHOICE) == []
    assert votes.check_words({**CHOICE, "words": {"A": "TAKE SHOWER", "B": "TRASH"}})
    assert votes.check_words({**CHOICE, "words": {"A": "TRASH", "B": "trash"}})
    assert votes.check_words({**CHOICE, "words": {"A": "SHOWER"}})
    assert votes.vote_words({**CHOICE, "words": {"A": "SHOWER"}}) == {}   # half-named = letters only


def test_caption_and_card_use_the_words():
    from datetime import datetime, timezone

    s = Series.load("compliant")
    post = {"n": 3, "title": "T", "question": CHOICE["question"], "options": CHOICE["options"],
            "words": CHOICE["words"]}
    text = cartoon_caption(s, post, datetime(2026, 12, 2, 20, tzinfo=timezone.utc))
    assert "Comment SHOWER or TRASH." in text and "TRASH: Take out the trash" in text
    im = reel.card(s, "choice", {"choice": CHOICE})
    assert im.size == (reel.W, reel.H)


def test_stat_badge_draws_in_the_top_right_corner():
    s = Series.load("compliant")
    plain = reel.caption_overlay(s, "He waits.", 3)
    with_stat = reel.caption_overlay(s, "He waits.", 3, stat="SUSPICION 35%")
    corner = (reel.W - 400, 60, reel.W - 40, 200)
    assert plain.crop(corner).getbbox() is None
    assert with_stat.crop(corner).getbbox() is not None
    reel.stat_badge(ImageDraw.Draw(plain), s, "HULL")   # a name with no value still draws
