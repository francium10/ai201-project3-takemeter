# TakeMeter — planning.md

> Design document, written before data collection and updated during annotation.
> Working notebook: label definitions, edge-case rules, collection plan,
> evaluation reasoning, and the hard annotation decisions I hit along the way.

---

## 1. Community

**Community:** r/soccer (the main European/global football subreddit on Reddit).

**Why this community:** r/soccer is one of the largest sports communities online, and its discourse splits cleanly into three registers that coexist in every thread: genuine **tactical** breakdown (formations, pressing, xG), sincere **opinion** (player and club takes, transfer debates), and the subreddit's signature **banter** — rivalry jokes, memes, and sarcasm that r/soccer is arguably more famous for than its analysis. That three-way split is a real, community-recognized feature of how people post there, which makes the labels grounded rather than imposed. It's also trivial to collect 200+ public comments across match threads, post-match threads, daily discussion, and transfer threads. Crucially, the **opinion vs banter** boundary is genuinely hard (a sarcastic take is both), which gives the classifier a real distinction to struggle with rather than an easy one.

---

## 2. Labels

Three labels, mutually exclusive, each statable in one sentence.

### `tactical`
**Definition:** The post analyzes *how or why* football is played — formations, pressing, build-up, player roles, match dynamics — grounded in a specific observation or statistic, explaining a mechanism rather than just asserting a judgment.

**Examples:**
1. "City's build-up works because the inverted fullback steps into midfield, creating a 3-2 base that's almost impossible to press — that's why they own the central third."
2. "Counter attacking works best against high defensive lines."

### `opinion`
**Definition:** A sincere subjective judgment or claim about players, clubs, managers, transfers, or rankings, asserted as a take *without* real tactical or statistical backing.

**Examples:**
1. "Messi is the greatest player of all time."
2. "Sacking the manager mid-season was the worst decision the board has made in years."

### `banter`
**Definition:** Humor, rivalry jabs, memes, or sarcasm where the post's *primary purpose* is to entertain or wind up rivals rather than to inform or sincerely argue.

**Examples:**
1. "Spurs winning a trophy? In this economy? 😭"
2. "United defence is a comedy show."

---

## 3. Hard Edge Cases

The genuinely ambiguous boundary is **`opinion` vs `banter`** — a sarcastic post often contains a real take wrapped in a joke. The second is **`tactical` vs `opinion`** — a post can name a tactical concept without actually explaining a mechanism.

**Decision rule (opinion vs banter):** Judge by *primary purpose*. Mainly a sincere point → `opinion`. Mainly humor, mockery, or rivalry, even if a take is buried inside → `banter`. The test: would the poster defend it as a serious argument, or is the humor the point?

**Decision rule (tactical vs opinion):** If the post explains a *mechanism* or cites *specific evidence* about how the game is played → `tactical`. If it only names a concept or asserts a judgment without explaining why → `opinion`.

**Three real decisions from annotation (these came up in the actual dataset):**

**Difficult example 1 — tactical vs opinion.**
Post: *"Croatia is the worst possible opponent because of the midfield. They may not be as fast but they are technically equivalent to the Spain midfield."*
Could be `opinion` (a take on a matchup) or `tactical`. **Decided `tactical`** — it gives a grounded reason (the midfield matchup, with a specific comparison to Spain's quality), which is a mechanism for *why*, not a bare assertion.

**Difficult example 2 — tactical vs opinion.**
Post: *"That formation doesn't suit their players at all."*
Names a tactical concept (formation), so it's tempting to call it `tactical`. **Decided `opinion`** — it states a judgment ("doesn't suit") but explains no mechanism: which players, why the shape fails. Naming a concept isn't the same as analyzing it. This is the cleanest illustration of the tactical/opinion rule.

**Difficult example 3 — opinion vs banter.**
Post: *"Big clubs always get favorable refereeing."*
Could be `banter` (a common rivalry gripe) or `opinion`. **Decided `opinion`** — it's asserted as a sincere standing grievance with no joke doing the work. Contrast with *"Referee must be sponsored by the opposition"* (labeled `banter`), where the mockery is the entire point.

---

## 4. Data Collection Plan & Outcome

**Source:** Public r/soccer comments and threads — Match and Post-Match Threads (banter + tactical), Daily Discussion and transfer threads (opinion), and tactics/analysis posts (tactical). A batch of short one-line takes was also assembled to cover each register.

**Labeling pipeline (what actually happened):**
1. Items assembled into a single list.
2. **Pre-labeled with Claude** using the definitions above (disclosed in AI Usage).
3. **Excluded 31 items** that don't fit the discourse taxonomy — news headlines, transfer-wire reports (`[Ornstein]`/`[Romano]`), player quotes (Pochettino, Maresca, Capello), factual recaps/stats, a historical recount (Heysel), and 2 junk `"text"` placeholders. These are reporting, not community *takes*, so labeling them would inject noise.
4. **Removed 6 exact duplicates** to prevent the same post landing in both train and test (leakage).
5. Every remaining label tagged `prelabeled` in the notes column for manual review.

**Final distribution (202 usable rows):**

| Label | Count | Share |
|-------|-------|-------|
| opinion | 97 | 48.0% |
| banter | 68 | 33.7% |
| tactical | 37 | 18.3% |
| **Total** | **202** | 100% |

No label exceeds the 70% hard limit. **Known limitation:** `tactical` (18.3%) sits just below the project's 20%-per-class guideline and is the minority class. If `tactical` per-class F1 comes back weak, the fix is to collect ~10–15 more real tactical posts (post-match top comments, tactics threads) rather than rebalance by deletion. I'm watching tactical specifically in evaluation.

---

## 5. Evaluation Metrics

Accuracy alone is insufficient: the classes are imbalanced (opinion 48% vs tactical 18%), so accuracy can be carried by the majority class. My set:

- **Overall accuracy** — headline number and the direct baseline-vs-fine-tuned comparison.
- **Per-class precision, recall, F1** — the core. Because `tactical` is the minority, its recall is the number most at risk; only per-class metrics surface a model that quietly ignores it.
- **Macro F1** — equal-weighted across classes, so the large `opinion` class can't mask a weak `tactical`. This is my primary single number given the imbalance.
- **Confusion matrix** — shows error *direction*. I expect the (true=`banter`, pred=`opinion`) cell (sarcasm) and the (true=`tactical`, pred=`opinion`) cell (concept-named-but-no-mechanism posts) to be the hot spots.

---

## 6. Definition of Success

- **Minimum bar (fine-tuning "worked"):** the fine-tuned model beats the Groq zero-shot baseline on both accuracy *and* macro F1.
- **Good-enough-to-be-useful:** macro F1 ≥ 0.70 with **no single class F1 below 0.55** — the floor matters because the minority `tactical` class is exactly the one a lazy model would drop.
- **Honestly hard ceilings:** I expect `opinion` vs `banter` (sarcasm) and `tactical` vs `opinion` (named-concept-no-mechanism) to cap the score. If `banter` F1 is high but `tactical` lags, that's a true result driven by the class imbalance, and I'll report it rather than hide it.
- **Red flag:** > 95% accuracy would make me suspect leakage (duplicates I missed) or labels that are too easy — several rows are short, clean, templated one-liners that may be trivially separable, so I'll specifically check whether the model is just keying on surface features (formation words → tactical, "Bro…" → banter).

---

## AI Tool Plan & Usage

**Label stress-testing (before annotating):** Gave Claude the three definitions and the opinion/banter rule and asked for borderline r/soccer posts on the boundary (see `label_stress_test.md`); used the matched pairs to confirm the definitions discriminate on the intended axis.

**Annotation assistance (used — disclosed):** Claude pre-labeled the full item list against the definitions; it also flagged news/quote/duplicate rows for exclusion. **I review and correct every `prelabeled` row myself** — the labels are a first draft, not the final answer. Rows are tagged `prelabeled` in the notes column so the count is auditable.

**Failure analysis (after evaluation):** I'll paste `wrong_predictions.json` into Claude, ask for systematic patterns (sarcasm misreads, tactical-concept-without-mechanism, short-post failures), then verify each pattern against the actual posts before it goes in the report.

---

## Notebook / Pipeline Notes

- Base model: `distilbert-base-uncased`, fine-tuned on Colab T4.
- 70/15/15 stratified split, seed 42; test set locked and reused for baseline + fine-tuned model.
- Defaults: 3 epochs, lr 2e-5, batch 16, max_length 256. Any change documented in README.
- Baseline: Groq `llama-3.3-70b-versatile`, zero-shot, temperature 0, single-word output.
