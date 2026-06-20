# r/soccer Data Collection Playbook

Goal: **210 real labeled comments** (~70 per label) in about 60–90 minutes.
Target slightly over 200 so you can drop any you misjudge and still clear the bar.

---

## The core idea: match thread type to label

Different r/soccer threads are *dense* in different labels. Don't hunt randomly —
go where each label lives.

| Label | Where it's dense | What to look for |
|-------|-----------------|------------------|
| **banter** | **Match Threads, Post-Match Threads (esp. after a big team loses or a derby), Free Talk Friday** | Jokes, rivalry jabs, memes, sarcasm, emoji. "Spurs winning a trophy? In this economy?" Easiest to collect — r/soccer runs on this. |
| **opinion** | **Daily Discussion thread, transfer threads, tier/ranking posts, "unpopular opinion" threads** | Sincere takes with no mechanism. "Haaland is the best striker alive", "sacking him was a mistake". |
| **tactical** | **Post-Match Thread top comments, dedicated tactics/analysis posts, "why is [club] struggling" threads** | Formations, pressing, xG, player roles, mechanisms. The HARDEST to collect — budget the most time here. |

**Practical route (in this order):**
1. **Tactical first** (scarcest) — open a recent Post-Match Thread, sort comments by Top, pull the substantive ones that explain *how/why*. Then find 1–2 tactics posts. Target ~70.
2. **Opinion next** — Daily Discussion + transfer threads + ranking posts. Target ~70.
3. **Banter last** (fastest) — any Match Thread or post-derby thread. Target ~70.

---

## Finding the threads

On r/soccer, use the search bar and pinned threads:
- **Match / Post-Match Threads:** posted for every major fixture; search `flair:"Post Match Thread"` or browse Hot during a matchweek.
- **Daily Discussion:** pinned at the top — dense with opinions and mid-level tactical takes.
- **Transfer content:** search `transfer`, `sign`, `rumour`, or browse during a window.
- **Tactical posts:** search `tactics`, `why are`, `pressing`, `build-up`, `analysis`, `breakdown`.
- **Banter:** Match Threads of big clubs, post-defeat threads, and Free Talk Friday.

Off-season or quiet week? Search archived Post-Match Threads from the most recent
big tournament or title run — still public, still rich.

---

## The 60–90 minute workflow

1. **Collect raw, unlabeled first (~30 min).** Open your working CSV. Paste comment text into the `text` column only — don't label yet. Grab ~210 across the thread types above.
   - Keep comments roughly 1–4 sentences. Skip one-word posts ("scenes", "lol") — no signal.
   - Strip Reddit cruft: no usernames, no "Edit:", no quoted parent comments.
   - Avoid quote-replies — they're impossible to label without the parent.

2. **Pre-label with the LLM (~10 min).** Paste batches of ~20 into `prelabel_prompt.txt`. It returns a label per post. Paste into the `label` column. **First draft, not the answer.**

3. **Review every pre-label (~30 min). The real work.** Read each post against `labeling_rubric.md`. For opinion vs banter, apply the rule: *is the primary purpose a sincere point, or is it humor?* Mark any post that made you pause in `notes`.

4. **Balance check (~5 min).** Run `python validate_dataset.py dataset.csv`. Thin class? Go back to its thread type.

5. **Record 3 hard cases.** You'll hit 3+ posts that genuinely sat between two labels (usually a sarcastic take). Copy them into `planning.md` → Hard Edge Cases with what you decided and why. Required for the README.

---

## Disclosure reminder

If you use the LLM pre-labeling step, you **must** disclose it in your README's
AI Usage section: which tool, roughly how many rows, and that you reviewed and
corrected every pre-assigned label. Mark pre-labeled rows `prelabeled` in the
`notes` column so you can report the count honestly. This is allowed and
encouraged by the project — just disclose it.

---

## Quick quality bar for each post you keep

- ✅ 1–4 sentences, self-contained, makes sense without the parent comment
- ✅ Clearly sits in one label after you apply the rubric
- ❌ One-word posts, pure emoji, links-only, or quote-replies
- ❌ Anything you can't label without seeing what it replied to

Aim for variety *within* each label — short and long tactical, calm and spicy
opinions, different jokes for banter. A model trained on 70 near-identical posts
per class learns the template, not the concept.
