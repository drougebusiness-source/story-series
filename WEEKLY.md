# The weekly loop (owner, 2026-11-19)

One episode per series every **Monday, Wednesday and Friday evening** (Central):
6 PM COMPLIANT (@citizen.213), 7 PM THE LAST DRAFT (@lastdraft.survival), 8 PM ROLL FOR FATE (@roll.for.fate),
9 PM DRIFTBORN (@driftborn.saga). Episode 1 of all four goes out Friday 2026-11-20.

**Video check: ON** (owner confirmed 2026-11-19: "Show me first")
(While ON, the owner OKs each finished batch of videos before it's queued. The owner turns it OFF by saying so;
then a video that passes the quality gate is queued on its own. Scripts ALWAYS need the owner's OK.)

## ⏸ Hold this week (owner, 2026-11-23)
"We are going to go ahead and wait until Friday and give them time to actually vote."
- EP1 voting is reopened on all four until **Thursday 11-26, noon Central** (`close_at` in each state.json).
- `hold_until: "2026-11-27"` in each series.yaml: nothing posts Monday or Wednesday; EP2 posts **Friday 11-27** at the usual slots.
- Thursday after the count (Sloane): the approved EP2 scripts follow the story's pick (COMPLIANT B, LAST DRAFT A,
  ROLL FOR FATE B with d20 = 19, DRIFTBORN B). Where a series' real winner is the same (or there's still no winner),
  keep its ep2.yaml. Where it differs, rewrite that ep2.yaml for the real winner and list it for a fresh OK.
- After Friday's post, delete the `hold_until` lines; the normal Mon/Wed/Fri loop resumes Monday 11-30.

## The cycle

| Step | When (Central) | Who / where | What happens |
|---|---|---|---|
| 1. Post | Mon/Wed/Fri 6-9 PM | GitHub "Post episode" | Posts release `<series>-epN` if it's there, opens the vote. Missing = skipped (posts next slot). |
| 1b. Post check | 20 min after each slot (6:20, 7:20, 8:20, 9:20 PM) | PC: Windows tasks "Story post check - <series>" (`post_check.py`, no Claude) | Up? done. Queued but not up (GitHub's timer missed)? starts the post job, re-checks at ~7 and ~10 min; still down = `review/POST-FAILED-<series>-<date>.txt`. Log: `logs/post-check.log`. |
| 2. Votes close | Noon the day before the next episode: **Sun** (for Fri), **Tue** (for Mon), **Thu** (for Wed) | GitHub "Count votes" (~12:10 PM) | Counts A/B comments up to the close, saves `result` in `<series>/state.json`. |
| 3. Write | Same day, ~12:45 PM | PC task "Sloane, next story episodes" | Pulls the votes, writes `<series>/cartoon/epN.yaml` for each series, one script review file, one approval item. |
| 4. Owner OKs the scripts | Any time that afternoon/evening | Agent Office Approve button | (hq/approvals.md item "Story EPN scripts".) |
| 5. Render | Every 2 h, 7 AM-11 PM, once approved | PC task "Story episodes: render and queue" | `render.py <series> epN` → quality gate. PASS → `review/EPN-<SERIES>.mp4`. |
| 6. Owner OKs the videos | Before the post slot | Agent Office Approve button | Only while Video check is ON (item "Story EPN videos"). |
| 7. Queue | Right after 6 (or 5 when OFF) | same render task | `python publish.py <series> epN` → GitHub release → step 1 posts it. **Instagram only (owner 12-01):** `instagram_only: true` in each series.yaml switches off the YouTube/TikTok cross-posting. |

Deadline: a series whose episode isn't queued by its slot just skips that slot and posts at the next one; the
vote stays open meanwhile (the post job only ever posts the next episode in order). Nothing is ever made up.

## Rules the scheduled jobs follow
- **The first 2 seconds (owner, 2026-11-23: more views).** Every script starts with a `hook:` line (under 8
  words) that names the danger or the twist, e.g. `hook: He's deleted 11,000 people.` It is shown big on screen
  for the first 2 s, it is the first thing said or shown, and it opens the caption. Shot 1 shows the danger in
  that same second (no slow world set-up before it; the decision line comes right after the hook).
- **Votes from every platform** (no-op while `instagram_only`: Instagram comments only). Before writing, run `.venv/Scripts/python crosspost.py votes <series>` for each
  series: it adds the YouTube comment votes to the Instagram count in state.json (TikTok can't be counted).
- **Engagement runs itself:** the account posts its own first comment ("👇 Comment A or B…"), GitHub's "Answer
  votes" job replies "B counted 🗳️" to each vote every 4 h, and the next caption thanks voters by @name.
- The vote is the story. `result.winner` A/B picks what happens; no winner (no votes, tie, or a comment-read error)
  = the writer chooses the more dramatic option and the episode says "The story chose". Never ignore a winner.
- ROLL FOR FATE: an option marked "(roll 13+)" that wins is rolled in code, once:
  `.venv/Scripts/python -c "import secrets; print(secrets.randbelow(20) + 1)"`, written into the script
  (a comment line `# d20 roll: 14 (needed 13+)`) and shown on screen. Never re-roll.
- Every script follows WRITING.md, the series' BRAND.md / SEASON1.md / FLOW.md / CANON.md, the episode-1 YAML
  format (`<series>/cartoon/ep1.yaml`), the locked voices in `cartoon/voices.yaml` (OWNER PICK: never change),
  the existing sets in `cartoon/sets.yaml` (same place = same look), and the short form: 15-29 s, open on the
  decision itself as a story fact ("Ezra copied his sister's file."), NEVER "Last time, the story chose / you
  chose" (owner 12-01; qa.py fails it from EP3), end with the question spoken over the vote screen: "Vote A or B
  in the comments."
- **Mouths match the voice (owner 12-01).** A talking shot speaks its own line in the video and is voice-swapped
  (same timing). Never `voice_tts:` on a talking shot (qa.py fails it). Accents come from the voice brief, which
  the video prompt now includes.
- **A thing that changes look between shots transforms on screen (owner 12-01, the Driftborn robot):**
  `transform_out: '<colour>'` on the shot before the change (shake + flash, free). Better still, keep its design.
- After a vote is used, append the canon line to `<series>/CANON.md`:
  `- Ep N "Title" (audience voted B, 12-5 | no votes: story chose A): what happened.`
- Renders: `NO_NEW_VIDEO=1` for word/sound fixes, never filter voices, never post without `PASS.json`.
- Costs: Gemini art/animation is prepaid; ElevenLabs credits reset monthly (the 22nd). If credits run out, stop and
  tell the owner; never buy anything.
- Git: the GitHub jobs commit `state.json`. Always `git pull --rebase` before work and before pushing.
