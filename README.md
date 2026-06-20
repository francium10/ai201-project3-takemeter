# TakeMeter ⚽ — Discourse-Quality Classification for r/soccer

A fine-tuned text classifier that labels r/soccer posts as **tactical**, **opinion**, or **banter**, compared against a Groq `llama-3.3-70b-versatile` zero-shot baseline.

Built for CodePath AI201, Project 3.

> **How to read this README:** sections marked `[FILL AFTER COLAB RUN]` need numbers
> from your `evaluation_results.json` / `confusion_matrix.png`. Everything else is
> design documentation. Replace every bracketed placeholder before submitting.

---

## Community Choice and Reasoning

**Community:** r/soccer (the main European/global football subreddit).

r/soccer is one of the largest sports communities online, and its discourse splits into three registers that coexist in nearly every thread: genuine **tactical** breakdown (formations, pressing, xG), sincere **opinion** (player/club/transfer takes), and the subreddit's signature **banter** — rivalry jokes, memes, and sarcasm it's arguably more famous for than its analysis. That three-way split is a real, community-recognized feature of how people post there, so the labels are grounded rather than imposed. The **opinion vs banter** boundary is genuinely hard — a sarcastic post is both a take and a joke — which gives the classifier a real distinction to wrestle with rather than an easy one. 200+ public comments are trivial to collect across match threads, post-match threads, daily discussion, and transfer threads.

---

## Label Taxonomy

Three mutually exclusive labels:

| Label | Definition | Example |
|-------|-----------|---------|
| **tactical** | Analyzes *how/why* football is played (formations, pressing, build-up, player roles, dynamics), grounded in a specific observation or stat — explains a mechanism, doesn't just assert. | "City's build-up relies on the inverted fullback stepping into midfield, creating a 3-2 base that's almost impossible to press." |
| **opinion** | A sincere subjective judgment about players, clubs, managers, transfers, or rankings, asserted as a take *without* real tactical/statistical backing. | "Haaland is the most complete striker in the world right now and it's not close." |
| **banter** | Humor, rivalry jabs, memes, sarcasm; the *primary purpose* is to entertain or wind up rivals, not to inform or sincerely argue. | "Spurs winning a trophy? In this economy? 😭" |

**Second example per label:**
- **tactical:** "United concede on the counter because both fullbacks push so high with no cover behind them; every transition there's space in the channels."
- **opinion:** "Sacking the manager mid-season was the worst decision the board has made in years."
- **banter:** "United fans really logging on today like nothing happened 💀"

The decision boundary in one sentence: **is the primary purpose humor** (banter), and if not, **does it explain a mechanism/cite evidence** (tactical) or just assert a take (opinion). Full definitions and the borderline-case rule are in `planning.md`; the boundary probes used to validate the definitions are in `label_stress_test.md`.

Because the classes are imbalanced (opinion 48% / banter 34% / tactical 18%), **macro F1 is the primary metric** — it weights all three classes equally, so the large `opinion` class can't mask a weak minority `tactical` class.

---

## Data Collection, Labeling, and Distribution

**Source:** Public r/soccer comments and threads — Match and Post-Match Threads (banter + tactical), Daily Discussion and transfer threads (opinion), and tactics/analysis posts (tactical), plus a batch of short one-line takes covering each register.

**Labeling process:** Items were assembled into a single list, **pre-labeled with Claude** against the `planning.md` definitions, then **every label reviewed and corrected by hand** (rows tagged `prelabeled` in the notes column for auditability — see AI Usage). During review, **31 items were excluded** as not fitting the discourse taxonomy — news headlines, transfer-wire reports (`[Ornstein]`/`[Romano]`), player quotes (Pochettino, Maresca, Capello), factual stats/recaps, a historical recount, and 2 junk placeholders — and **6 exact duplicates were removed** to prevent the same post appearing in both train and test (leakage).

**Label distribution (202 usable rows):**

| Label | Count | Share |
|-------|-------|-------|
| opinion | 97 | 48.0% |
| banter | 68 | 33.7% |
| tactical | 37 | 18.3% |
| **Total** | 202 | 100% |

No label exceeds the 70% limit. **Known limitation:** `tactical` (18.3%) is just under the 20%-per-class guideline and is the minority class — its per-class F1 is the metric most at risk, and the fix if it underperforms is to collect ~10–15 more real tactical posts rather than rebalance by deletion.

**Three genuinely difficult examples** (also in `planning.md` → Hard Edge Cases):

1. **Post:** "Croatia is the worst possible opponent because of the midfield. They may not be as fast but they are technically equivalent to the Spain midfield." — could be `opinion` or `tactical`. **Decided:** `tactical`, because it gives a grounded reason (the midfield matchup, with a specific quality comparison) — a mechanism for *why*, not a bare claim.
2. **Post:** "That formation doesn't suit their players at all." — names a formation, so tempting to call `tactical`. **Decided:** `opinion`, because it asserts a judgment ("doesn't suit") but explains no mechanism — which players, why the shape fails. Naming a concept isn't analyzing it.
3. **Post:** "Big clubs always get favorable refereeing." — could be `banter` (rivalry gripe) or `opinion`. **Decided:** `opinion`, a sincere standing grievance with no joke doing the work — contrast "Referee must be sponsored by the opposition" (`banter`), where mockery is the point.

---

## Fine-Tuning Approach

- **Base model:** `distilbert-base-uncased` (HuggingFace), a 66M-parameter distilled BERT — small enough to fine-tune in minutes on a free T4, strong enough for short-text classification.
- **Setup:** Single labeled CSV → stratified 70/15/15 train/val/test split (seed 42) → tokenized at max_length 256 → fine-tuned with the HuggingFace `Trainer`, best checkpoint by validation macro-F1.
- **Hyperparameters:** 3 epochs, learning rate 2e-5, batch size 16. `[If you changed any, say which and why here.]`

**Key hyperparameter decision:** `[Write your real decision. Example: "I kept the learning rate at 2e-5 rather than going higher because with ~150 training examples a larger LR made the validation macro-F1 swing between epochs; 2e-5 gave smoother, monotonic improvement and best-checkpoint selection landed on epoch 3." Replace with what you actually observed.]`

---

## Baseline (Zero-Shot Groq)

**Model:** `llama-3.3-70b-versatile` via Groq, zero-shot, temperature 0, classifying the same locked test set.

**Prompt:** the model receives the three label definitions and the tactical/opinion and opinion/banter decision rules, and is instructed to output **only** one label word so parsing stays clean. (Full prompt text is in the notebook, Section 5.)

**How results were collected:** every test post is sent individually; responses are normalized (lowercased, punctuation stripped) and matched to a label. Unparseable responses are flagged — `[X]%` were unparseable on this run `[FILL: should be under ~10%]`.

---

## Evaluation Report

### Overall metrics — both models  `[FILL AFTER COLAB RUN]`

| Metric | Groq baseline | Fine-tuned DistilBERT |
|--------|--------------|----------------------|
| Accuracy | `[0.xx]` | `[0.xx]` |
| Macro F1 | `[0.xx]` | `[0.xx]` |

Fine-tuning changed accuracy by `[+/- 0.xx]`. `[One sentence: did it beat the baseline on both accuracy and macro F1? If not, what did you check — leakage, imbalance, training bug?]`

### Per-class metrics  `[FILL AFTER COLAB RUN]`

| Label | Baseline P / R / F1 | Fine-tuned P / R / F1 |
|-------|--------------------|----------------------|
| tactical | `[.xx / .xx / .xx]` | `[.xx / .xx / .xx]` |
| opinion | `[.xx / .xx / .xx]` | `[.xx / .xx / .xx]` |
| banter | `[.xx / .xx / .xx]` | `[.xx / .xx / .xx]` |

### Confusion matrix (fine-tuned)

![Confusion matrix](confusion_matrix.png)

`[1–2 sentences reading the matrix: which off-diagonal cell is largest, and in which direction. Expected hot spots are (true=banter, pred=opinion) — sarcasm — and (true=tactical, pred=opinion) — posts that name a concept without explaining a mechanism, worsened by tactical being the minority class.]`

### Three wrong predictions, analyzed  `[FILL AFTER COLAB RUN]`

For each, go past "it got it wrong" — name the confused pair, say why the boundary is hard, and whether it's a labeling problem or a data problem.

1. **Post:** `[text]` — true `[label]`, predicted `[label]` (conf `[0.xx]`). **Why:** `[e.g. "A sarcastic take on a transfer — the model read the sincere-sounding words and called it opinion, missing that the primary purpose was mockery. This is the core opinion/banter boundary; likely a data issue — too few banter examples that contain real football vocabulary."]`
2. **Post:** `[text]` — true `[…]`, predicted `[…]`. **Why:** `[…]`
3. **Post:** `[text]` — true `[…]`, predicted `[…]`. **Why:** `[…]`

### Sample Classifications  `[FILL AFTER COLAB RUN]`

3–5 test posts run through the fine-tuned model (from `sample_classifications.json`):

| Post (truncated) | Predicted | Confidence | Correct? |
|------------------|-----------|-----------|----------|
| `[text]` | `[label]` | `[0.xx]` | `[✅/❌]` |
| `[text]` | `[label]` | `[0.xx]` | `[✅/❌]` |
| `[text]` | `[label]` | `[0.xx]` | `[✅/❌]` |
| `[text]` | `[label]` | `[0.xx]` | `[✅/❌]` |

**Why one correct prediction is reasonable:** `[Pick a correct row and explain: "The model labeled this tactical with 0.93 confidence; the post cites a specific mechanism (inverted fullback → 3-2 base) which is exactly the how/why signal the tactical label is built on."]`

---

## Reflection: What the Model Learned vs. What I Intended

`[The highest-value section. 1–2 paragraphs on the GAP between your label definitions and the model's actual decision boundary — not a list of errors. Guiding questions:]`

- `[What surface feature did the model likely overfit to? e.g. "It seems to treat emoji and short length as banter signals, so a genuine one-line tactical point with a 🔥 got misread. It learned 'looks like a joke' rather than 'primary purpose is humor.'"]`
- `[What did it miss? e.g. "Sarcastic takes that use sincere football vocabulary — it keys on the vocabulary and calls them opinion, missing the mockery."]`
- `[What would fix it? More banter examples containing real football terms; more tactical examples that are short or contain emoji; a tighter opinion/banter signal in the data.]`

---

## Spec Reflection

**One way the spec helped:** `[e.g. "Writing the opinion/banter rule as 'judge by primary purpose' before annotating forced me to commit to a consistent call on sarcastic takes, so my 200 labels didn't drift on the hardest boundary."]`

**One way my implementation diverged:** `[e.g. "I planned roughly balanced 70/70/70 classes, but after excluding news/quotes and deduping, tactical landed at only 18% (37 rows) while opinion rose to 48%. Rather than delete opinion examples to force balance, I kept the natural distribution and made macro-F1 my primary metric so the minority tactical class stays honest in evaluation."]`

---

## AI Usage

At least two specific instances:

1. **Annotation assistance / pre-labeling (disclosed):** I used Claude to pre-label the full item list against my three definitions, and to flag rows that didn't fit the taxonomy (news headlines, transfer-wire reports, player quotes) plus exact duplicates. I then **reviewed and corrected every `prelabeled` row myself** — for example, I kept "That formation doesn't suit their players at all" as `opinion` rather than `tactical` because it names a concept without explaining a mechanism. The exclusions (31 rows) and duplicate removals (6 rows) were applied before training; rows carry a `prelabeled` tag in the notes column so the AI-assisted count is auditable.
2. **Label stress-testing (design):** I gave Claude my three definitions and the opinion/banter rule and asked it to generate borderline r/soccer posts on the boundary (see `label_stress_test.md`). `[What you changed: e.g. "Two sarcastic probes were genuinely 50/50 under my first definition, so I added the 'would the poster defend it as a serious argument' test before annotating."]`
3. **Failure-pattern analysis (evaluation):** I pasted `wrong_predictions.json` into Claude and asked it to identify systematic error patterns, then verified each against the actual posts. `[Fill after Colab run: what it proposed and what you confirmed or overrode.]`

---

## Repo Contents

```
ai201-project3-takemeter/
├── planning.md                  # Design doc — labels, edge rules, eval plan, AI plan
├── label_stress_test.md         # Boundary probes used to validate definitions
├── dataset.csv                  # 202 labeled examples (tactical/opinion/banter)
├── validate_dataset.py          # Local CSV checker — run before uploading to Colab
├── colab_addon_cells.py         # Paste-at-end Colab cells: save model, rich export, calibration
├── app.py                       # Deployment interface (stretch) — loads model, classifies
├── requirements.txt             # For app.py
├── evaluation_results.json      # Downloaded from Colab (add-on Cell B)
├── confusion_matrix.png         # Downloaded from Colab (Section 4)
├── calibration.png              # Downloaded from Colab (add-on Cell C, stretch)
├── wrong_predictions.json       # Downloaded from Colab (add-on Cell B, for failure analysis)
└── README.md                    # This file
```

Your Colab notebook itself can also be committed (File → Download .ipynb) or linked from the top of this README.

## How to Reproduce

1. `python validate_dataset.py dataset.csv` — confirm the dataset is clean.
2. Open the notebook in Colab, set runtime to **T4 GPU**, add `GROQ_API_KEY` via the 🔑 Secrets panel.
3. Run Sections 1–6 in order (upload CSV → split/tokenize → fine-tune → evaluate → Groq baseline → compare/export). If the runtime resets, re-run from Section 1.
4. **Paste the add-on cells** (`colab_addon_cells.py`) at the end and run them:
   - **Cell A** saves + zips the fine-tuned model (for the deployment app)
   - **Cell B** writes a richer `evaluation_results.json` (per-class P/R/F1, macro-F1, confusion matrix, sample classifications, wrong predictions) and `wrong_predictions.json`
   - **Cell C** runs the confidence-calibration analysis and saves `calibration.png`
5. Download `evaluation_results.json`, `confusion_matrix.png`, `calibration.png`, and `wrong_predictions.json`; commit them.
6. Paste the printed per-class numbers and sample-classifications into the `[FILL]` spots in this README, write the 3 wrong-prediction analyses and the reflection.
7. *(Deployment stretch)* download `takemeter_finetuned.zip`, unzip it next to `app.py`, `pip install -r requirements.txt`, run `python app.py`.

---

## Stretch Features Implemented

**1. Deployed interface** (`app.py`): a Gradio app that accepts a new r/soccer post, runs it through the fine-tuned classifier, and displays the predicted label plus confidence across all three classes. Run instructions in "How to Reproduce" step 7.

**2. Confidence calibration** (`calibration.png`, add-on Cell C): bins the fine-tuned model's predictions by confidence (0.5–0.7, 0.7–0.9, 0.9–1.0) and reports accuracy within each bin, plus the overall calibration gap (mean confidence − overall accuracy). This answers whether a high-confidence prediction is actually more likely to be correct than a low-confidence one. `[FILL AFTER COLAB RUN: state the result, e.g. "predictions in the 0.9–1.0 bin were correct 92% of the time vs 61% in the 0.5–0.7 bin, so confidence is meaningful," or "the model was overconfident by 0.14 — high confidence did not reliably mean correct."]`

`[Optional additions if you do them — update planning.md first: inter-annotator reliability (Cohen's kappa on 30+ shared examples), or a deeper systematic error-pattern writeup beyond the 3 individual failures.]`
