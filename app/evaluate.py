"""Evaluate a single expected occupation per profile, with explicit tie handling."""

import argparse
import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean

import numpy as np

from .catalog import DATA
from .engine import Engine


def evaluate(path, reviewed):
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.DictReader(f) if not reviewed or r["reviewer"].strip()]
    if not rows:
        raise SystemExit(
            "No reviewed rows. Validate labels and fill the reviewer column first."
        )
    engine = Engine()
    ranks = defaultdict(list)
    print(
        "reviewed only" if reviewed else "development set (includes unreviewed labels)"
    )
    for row in rows:
        target = engine.ids[row["expected"]]
        scores, _, _ = engine.rank(row["text"])
        for method, values in scores.items():
            # Conservative: last position among tied scores.
            ranks[method].append(int(np.sum(values >= values[target])))
    print("method       n    Hit@1   Hit@5    MRR")
    for method, pos in ranks.items():
        print(
            f"{method:10} {len(pos):3}    {mean(i <= 1 for i in pos):.3f}   "
            f"{mean(i <= 5 for i in pos):.3f}   {mean(1 / i for i in pos):.3f}"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", type=Path, default=DATA / "review.csv")
    parser.add_argument("--reviewed", action="store_true")
    args = parser.parse_args()
    evaluate(args.file, args.reviewed)
