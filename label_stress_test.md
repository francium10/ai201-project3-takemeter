# Label Stress Test — tactical / opinion / banter

Borderline r/soccer-style posts generated to probe the label boundaries *before*
annotating 200 examples. For each: the candidate labels, my ruling under the
planning.md decision rule, and the reasoning.

These are synthetic probe posts for design-testing only — **not** part of the
training dataset.

---

### Boundary: opinion ↔ banter (the hard one — sarcasm)

**1.** "Oh yeah, City definitely won that one fairly 🙄"
- Candidates: opinion / banter
- **Ruling: banter.** There's an implied take (officiating/financial advantage), but the primary purpose is mockery — the eye-roll emoji and sarcasm carry it. Humor is the point.

**2.** "I genuinely think City have been the better-run club for a decade and people let the noise distract them."
- Candidates: opinion / banter
- **Ruling: opinion.** Same broad subject as #1, but stated sincerely with no joke. The poster would defend it as an argument. The matched pair to #1.

**3.** "Spurs winning a trophy? In this economy? 😭"
- Candidates: opinion / banter
- **Ruling: banter.** Pure rivalry joke. No sincere claim being argued.

**4.** "Honestly Spurs are closer to a trophy than people think — the squad depth is finally there."
- Candidates: opinion / banter
- **Ruling: opinion.** Sincere judgment about squad quality, no humor. Matched pair to #3.

---

### Boundary: tactical ↔ opinion

**5.** "Rice is the best midfielder in the league."
- Candidates: tactical / opinion
- **Ruling: opinion.** Bare ranking claim, no mechanism or evidence.

**6.** "Rice has been elite because Arteta lets him roam from the left-8 spot — he breaks up counters before they start and that's why Arsenal concede so few transition chances."
- Candidates: tactical / opinion
- **Ruling: tactical.** Explains a mechanism (roaming left-8 → counters broken early) tied to an outcome. Same player as #5, but here the football is explained.

**7.** "Arsenal need a new striker, simple as that."
- Candidates: tactical / opinion
- **Ruling: opinion.** A bare prescription. No explanation of *why* the current setup costs them.

**8.** "Arsenal's strikers are under-finishing — about 8 goals below xG over 10 games — so the chances are there, it's conversion, not creation."
- Candidates: tactical / opinion
- **Ruling: tactical.** Specific stat (xG gap) + a diagnosis (conversion not creation). Argues the mechanism.

---

### Boundary: tactical ↔ banter

**9.** "United's high line is so good even their own defenders can't keep up with it 💀"
- Candidates: tactical / banter
- **Ruling: banter.** Mentions a tactical concept (high line) but the purpose is mockery (the skull emoji, the joke about their own defenders). Humor first, no real analysis.

**10.** "United's high line gets exposed because the center-backs lack recovery pace and the midfield doesn't screen the channels — every ball over the top is a chance."
- Candidates: tactical / banter
- **Ruling: tactical.** Same concept as #9, but a genuine mechanism is explained (no recovery pace + no midfield screen → balls over the top). Sincere analysis.

---

## Outcome

All ten were rulable, and the matched pairs (#1/#2, #3/#4, #5/#6, #7/#8, #9/#10)
confirm the boundaries discriminate on the intended axes: **primary purpose —
sincere vs humor** (opinion vs banter) and **mechanism/evidence vs bare
assertion** (tactical vs opinion/banter). No definition changes needed before
annotation. The thinnest boundary in practice is sarcastic posts that carry a
real take (#1, #9) — I'll default those to `banter` whenever the humor is doing
the heavy lifting, and note the close calls in the `notes` column for my three
required hard examples.
