"""
validate_dataset.py — sanity-check your labeled CSV before uploading to Colab.

Usage:
    python validate_dataset.py your_dataset.csv

Checks:
    - required columns present (text, label)
    - no empty text/label cells
    - every label is one of the allowed labels
    - at least 200 rows
    - no single label exceeds 70% of the data
    - flags duplicate texts (possible copy-paste errors / leakage risk)
    - warns if any FORMAT EXAMPLE rows from the template were left in
"""

import sys
import csv
from collections import Counter

ALLOWED_LABELS = {"tactical", "opinion", "banter"}
MIN_ROWS = 200
MAX_SHARE = 0.70


def validate(path: str) -> int:
    try:
        with open(path, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
    except FileNotFoundError:
        print(f"❌ File not found: {path}")
        return 1

    if not rows:
        print("❌ CSV is empty.")
        return 1

    problems, warnings = [], []

    # Columns
    cols = set(rows[0].keys())
    for required in ("text", "label"):
        if required not in cols:
            problems.append(f"Missing required column: '{required}'")
    if problems:
        for p in problems:
            print(f"❌ {p}")
        return 1

    # Row-level checks
    label_counts = Counter()
    seen_text = {}
    empty_text = empty_label = bad_label = template_rows = 0

    for i, row in enumerate(rows, start=2):  # row 1 is the header
        text = (row.get("text") or "").strip()
        label = (row.get("label") or "").strip()
        notes = (row.get("notes") or "").strip()

        if not text:
            empty_text += 1
            continue
        if not label:
            empty_label += 1
            continue
        if label not in ALLOWED_LABELS:
            bad_label += 1
            if bad_label <= 5:
                problems.append(f"Row {i}: label '{label}' not in {sorted(ALLOWED_LABELS)}")
            continue

        if "FORMAT EXAMPLE" in notes.upper() or "DELETE" in notes.upper():
            template_rows += 1

        label_counts[label] += 1
        key = text.lower()
        if key in seen_text:
            warnings.append(f"Row {i}: duplicate text (first seen row {seen_text[key]})")
        else:
            seen_text[key] = i

    total = sum(label_counts.values())

    # Aggregate problems
    if empty_text:
        problems.append(f"{empty_text} row(s) with empty text")
    if empty_label:
        problems.append(f"{empty_label} row(s) with empty label")
    if total < MIN_ROWS:
        problems.append(f"Only {total} valid rows — need at least {MIN_ROWS}")
    if template_rows:
        problems.append(f"{template_rows} FORMAT EXAMPLE template row(s) still present — delete them")

    if total:
        top_label, top_n = label_counts.most_common(1)[0]
        top_share = top_n / total
        if top_share > MAX_SHARE:
            problems.append(
                f"'{top_label}' is {top_share*100:.0f}% of the data "
                f"(>{int(MAX_SHARE*100)}%) — collect more minority-class examples"
            )

    # ── Report ────────────────────────────────────────────────────────────────
    print(f"\nFile: {path}")
    print(f"Valid rows: {total}\n")

    print("Label distribution:")
    for label in sorted(ALLOWED_LABELS):
        n = label_counts.get(label, 0)
        share = (n / total * 100) if total else 0
        bar = "█" * int(share / 2)
        print(f"  {label:<10} {n:>4}  ({share:4.1f}%) {bar}")
    print()

    if warnings:
        print(f"⚠️  {len(warnings)} warning(s):")
        for w in warnings[:10]:
            print(f"    {w}")
        if len(warnings) > 10:
            print(f"    ... and {len(warnings) - 10} more")
        print()

    if problems:
        print(f"❌ {len(problems)} problem(s) to fix before training:")
        for p in problems:
            print(f"    {p}")
        print()
        return 1

    print("✅ Dataset looks good — ready to upload to the notebook (Section 1).")
    print()
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python validate_dataset.py your_dataset.csv")
        sys.exit(2)
    sys.exit(validate(sys.argv[1]))
