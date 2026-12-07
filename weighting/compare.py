#!/usr/bin/env python3
import argparse
import csv
import itertools
import json
import sys
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from pathlib import Path


def read_scores(source, number=Decimal):
    categories = json.loads((source / "categories.json").read_text())
    category_weights = categories.pop("_overall_weights", {})
    suite_weights = {
        column: Decimal(str(category_weights.get(category, 1)))
        for category, columns in categories.items()
        for column in columns
    }
    arithmetic_weights = {suite: number(weight) for suite, weight in suite_weights.items()}

    scores = []
    with (source / "table.csv").open(newline="") as raw:
        for row in csv.DictReader(raw):
            reported = {
                column: number(row[column]) for column in suite_weights
                if row[column].strip().lower() not in {"", "n/a"}
            }
            if reported:
                equal = sum(reported.values()) / len(reported)
                total_weight = sum(arithmetic_weights[column] for column in reported)
                weighted = sum(
                    score * arithmetic_weights[column] for column, score in reported.items()
                ) / total_weight
                scores.append((row["model"], equal, weighted))
    return suite_weights, scores


def main(source):
    _, scores = read_scores(source)

    rank_by_equal = {
        model: rank for rank, (model, _, _) in
        enumerate(sorted(scores, key=lambda row: row[1], reverse=True), start=1)
    }
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["model", "equal_score", "weighted_score", "equal_rank", "weighted_rank"])
    for rank, (model, equal, weighted) in enumerate(
        sorted(scores, key=lambda row: row[2], reverse=True), start=1
    ):
        writer.writerow([model, f"{equal:.6f}", f"{weighted:.6f}", rank_by_equal[model], rank])

    reversals = sum(
        (left[1] - right[1]) * (left[2] - right[2]) < 0
        for left, right in itertools.combinations(scores, 2)
    )
    print(f"{reversals} strict pairwise reversals among {len(scores)} models", file=sys.stderr)


def read_overall_notes(source):
    notes = json.loads((source / "notes.json").read_text())
    return [note for note in notes if note.startswith("Overall ")]


def compare_snapshots(previous, current):
    def published(source):
        _, scores = read_scores(source, Fraction)
        by_model = {model: weighted for model, _, weighted in scores}
        if not by_model or len(by_model) != len(scores):
            raise ValueError(f"{source}: expected unique scored model rows")
        # Ties share a rank, so reordering rows alone cannot move a model.
        ranks = {}
        for rank, score in enumerate(sorted(by_model.values(), reverse=True), start=1):
            ranks.setdefault(score, rank)
        return by_model, ranks

    before, before_ranks = published(previous)
    after, after_ranks = published(current)
    common = sorted(before.keys() & after.keys())
    inputs = {}
    for name in ("notes.json", "categories.json", "table.csv"):
        inputs[name] = {
            "before": sha256((previous / name).read_bytes()).hexdigest(),
            "after": sha256((current / name).read_bytes()).hexdigest(),
        }
    print(json.dumps({
        "inputs_sha256": inputs,
        "overall_notes_before": read_overall_notes(previous),
        "overall_notes_after": read_overall_notes(current),
        "leaders_before": sorted(model for model in before if before_ranks[before[model]] == 1),
        "leaders_after": sorted(model for model in after if after_ranks[after[model]] == 1),
        "added_scored_models": sorted(after.keys() - before.keys()),
        "removed_scored_models": sorted(before.keys() - after.keys()),
        "score_changes": {
            model: {"before": str(before[model]), "after": str(after[model])}
            for model in common if before[model] != after[model]
        },
        "rank_changes": {
            model: {"before": before_ranks[before[model]], "after": after_ranks[after[model]]}
            for model in common if before_ranks[before[model]] != after_ranks[after[model]]
        },
        "strict_order_reversals_among_common_models": sum(
            (before[left] - before[right]) * (after[left] - after[right]) < 0
            for left, right in itertools.combinations(common, 2)
        ),
    }, indent=2))


def check_release(source, documented_weights_path):
    weights, scores = read_scores(source, Fraction)
    overall_notes = read_overall_notes(source)
    declares_equal = any("Every suite counts equally." in note for note in overall_notes)
    documented = dict.fromkeys(weights, Decimal(1)) if declares_equal else None
    if documented_weights_path:
        supplied = json.loads(documented_weights_path.read_text(), parse_float=Decimal)
        if supplied.keys() - weights.keys():
            raise ValueError("Documented weights contain unknown suite columns")
        documented = {suite: Decimal(supplied.get(suite, 1)) for suite in weights}
        if any(not value.is_finite() or value <= 0 for value in documented.values()):
            raise ValueError("Documented weights must be positive finite numbers")
    status = "review"
    if documented is not None:
        anchor = next(iter(weights))
        matches = all(
            weight * documented[anchor] == documented[suite] * weights[anchor]
            for suite, weight in weights.items()
        )
        if declares_equal and len(set(documented.values())) != 1:
            matches = False
        status = "consistent" if matches else "contradiction"
    if not scores:
        raise ValueError(f"{source}: no scored models")

    equal_lead = max(row[1] for row in scores)
    weighted_lead = max(row[2] for row in scores)
    reversals = 0
    rounding_robust = 0
    for left, right in itertools.combinations(scores, 2):
        equal_gap = left[1] - right[1]
        weighted_gap = left[2] - right[2]
        if equal_gap * weighted_gap < 0:
            reversals += 1
            # Each suite may differ by 0.05 from its public tenth. Even
            # with different covered suites, each mean moves at most 0.05.
            if min(abs(equal_gap), abs(weighted_gap)) > Fraction(1, 10):
                rounding_robust += 1

    print(json.dumps({
        "release": source.name,
        "status": status,
        "overall_notes": overall_notes,
        "suite_weights": {suite: str(weight) for suite, weight in weights.items()},
        "documented_weights": (
            {suite: str(weight) for suite, weight in documented.items()} if documented else None
        ),
        "models": len(scores),
        "equal_leaders": sorted(row[0] for row in scores if row[1] == equal_lead),
        "weighted_leaders": sorted(row[0] for row in scores if row[2] == weighted_lead),
        "strict_reversals": reversals,
        "strict_reversals_robust_to_suite_rounding": rounding_robust,
    }, indent=2))
    return {"consistent": 0, "contradiction": 1, "review": 2}[status]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Compare LiveBench overall score formulas.")
    parser.add_argument("source", type=Path, nargs="?", default=Path(__file__).resolve().parent)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--check-release", action="store_true")
    modes.add_argument("--compare-to", type=Path, metavar="PREVIOUS",
                       help="compare this snapshot with an earlier download of the same release")
    parser.add_argument("--documented-weights", type=Path)
    args = parser.parse_args()
    if args.check_release:
        sys.exit(check_release(args.source, args.documented_weights))
    if args.documented_weights:
        parser.error("--documented-weights requires --check-release")
    if args.compare_to:
        compare_snapshots(args.compare_to, args.source)
    else:
        main(args.source)
