"""Replay a LiveBench release's note, table, rank margins and robustness."""
import argparse
import csv
import hashlib
import itertools
import json
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
from pathlib import Path

RELEASES = ("20261014", "20261025", "20261106")
ROOT = Path(__file__).resolve().parent
EQUAL_NOTE = (
    "Overall is the mean of the suites a model has a score for. "
    "Blank and n/a cells are left out. Every suite counts equally."
)
WEIGHTED_NOTE = (
    "Overall is the weighted mean of the suites a model has a score for: "
    "Long Agentic 2×, Coding and Design 1.5×, every other suite 1×. "
    "Blank and n/a cells are left out."
)
HALF_UNIT = Fraction(1, 20)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manifest(path):
    return {name: checksum for checksum, name in
            (line.split() for line in path.read_text().splitlines())}


def number(value):
    return round(float(value), 9) if value is not None else None


def comparison(leader, rival, weights, rounded=False):
    """Minimum common relative weight tolerance admitting a tie."""
    gaps = []
    for left, right, weight in zip(leader, rival, weights):
        if rounded:
            left = max(0, left - HALF_UNIT)
            right = min(100, right + HALF_UNIT)
        gaps.append((left - right) * weight)
    margin = sum(gaps)
    absolute = sum(abs(gap) for gap in gaps)
    return max(Fraction(0), margin) / absolute if absolute else Fraction(0)


def ranking(rows, weights):
    scores = {
        model: sum(value * weight for value, weight in zip(values, weights)
                   if value is not None) / sum(
                       weight for value, weight in zip(values, weights)
                       if value is not None)
        for model, values in rows.items()
        if any(value is not None and weight for value, weight in zip(values, weights))
    }
    return dict(sorted(scores.items(), key=lambda item: (-item[1], item[0])))


def top(scores):
    max_score = max(scores.values())
    leaders = [model for model, value in scores.items() if value == max_score]
    margin = max_score - list(scores.values())[1] if len(scores) >= 2 else None
    return {"leaders": leaders, "score": number(max_score), "lead": number(margin)}


def client_scores(rows, weights):
    """Mirror the checked bundle's binary64 mean, then toFixed(2) and toFixed(1)."""
    results = {}
    for model, values in rows.items():
        numerator = denominator = 0.0
        for value, weight in zip(values, weights):
            if value is not None:
                numerator += float(value) * float(weight)
                denominator += float(weight)
        if denominator:
            internal = Decimal.from_float(numerator / denominator).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP
            )
            display = Decimal.from_float(float(internal)).quantize(
                Decimal("0.1"), rounding=ROUND_HALF_UP
            )
            results[model] = (internal, display)
    return dict(sorted(results.items(), key=lambda item: -item[1][0]))


def displayed_ties(scores):
    groups = {}
    for model, (_, display) in scores.items():
        groups.setdefault(str(display), []).append(model)
    return {score: names for score, names in groups.items() if len(names) > 1}


def read_notes(path):
    overall = [line for line in json.loads(path.read_text())
               if line.startswith("Overall ")]
    if overall == [EQUAL_NOTE]:
        return "equal", {}
    if overall == [WEIGHTED_NOTE]:
        return "weighted", {"Long Agentic": 2, "Coding": Fraction(3, 2),
                            "Design": Fraction(3, 2)}
    return "unrecognized", None


def replay(root, release):
    directory = root / release
    declared_rule, declared_weights = read_notes(directory / "notes.json")
    categories = json.loads((directory / "categories.json").read_text(),
                            parse_float=Fraction)
    configured = categories.pop("_overall_weights", {})
    if configured.keys() - categories.keys() or any(w <= 0 for w in configured.values()):
        raise ValueError(f"{release}: invalid suite weights")
    fields = [column for columns in categories.values() for column in columns]
    weights = tuple(Fraction(configured.get(cat, 1))
                    for cat, columns in categories.items() for _ in columns)
    equal = (Fraction(1),) * len(weights)
    agrees = declared_weights is not None and all(
        declared_weights.get(cat, 1) == configured.get(cat, 1) for cat in categories
    ) and declared_weights.keys() <= categories.keys()

    with (directory / "table.csv").open(newline="") as stream:
        reader = csv.DictReader(stream)
        if len(set(fields)) != len(fields) or set(reader.fieldnames) != {"model", *fields}:
            raise ValueError(f"{release}: category/CSV roster mismatch")
        rows = {}
        for record in reader:
            model = record.pop("model")
            if None in record or None in record.values() or not model or model in rows:
                raise ValueError(f"{release}: malformed or duplicate model row")
            values = tuple(None if record[field].strip().lower() in {"", "n/a"}
                           else Fraction(record[field]) for field in fields)
            if any(value is not None and not 0 <= value <= 100 for value in values):
                raise ValueError(f"{release}: score outside 0–100")
            rows[model] = values
    scores = ranking(rows, weights)
    equal_scores = ranking(rows, equal)
    singleton_suites = all(len(columns) == 1 for columns in categories.values())
    client = client_scores(rows, weights) if singleton_suites else None
    reversals = []
    for a, b in itertools.combinations(scores, 2):
        weighted_gap = scores[a] - scores[b]
        equal_gap = equal_scores[a] - equal_scores[b]
        if weighted_gap * equal_gap < 0:
            reversals.append(min(abs(weighted_gap), abs(equal_gap)))

    baseline_top = top(scores)
    complete = all(None not in row for row in rows.values())
    single_drop = {}
    radius = None
    if complete:
        leader = baseline_top["leaders"][0]
        for field in fields:
            kept = tuple(w if col != field else 0 for col, w in zip(fields, weights))
            single_drop[field] = top(ranking(rows, kept))
        radius = {}
        for rounded in (False, True):
            epsilon, rival = min((comparison(rows[leader], rows[model], weights,
                                             rounded=rounded), model)
                                 for model in rows if model != leader)
            radius["rounded_worst_case" if rounded else "published_cells"] = {
                "relative_weight_change": number(epsilon),
                "exact": str(epsilon),
                "challenger": rival,
            }
    return {
        "note_rule": declared_rule,
        "note_matches_config": agrees,
        "scored_models": len(scores),
        "seven_suite_coverage": complete and len(fields) == 7,
        "configured": baseline_top,
        "equal": top(equal_scores),
        "strict_reversals": len(reversals),
        "rounding_certified_reversals": sum(gap > 2 * HALF_UNIT for gap in reversals),
        "displayed_ties": displayed_ties(client) if client is not None else None,
        "displayed_scores": [str(display) for _, display in client.values()]
        if client is not None else None,
        "drop_one_suite": single_drop or None,
        "nearest_tie_by_reweighting": radius,
    }


def audit(root, baseline):
    old_inputs = manifest(baseline / "SHA256SUMS")
    old_notes = manifest(baseline / "NOTES.SHA256SUMS")
    result = {}
    archived = old_inputs | old_notes
    for release in RELEASES:
        row = replay(root, release)
        present = {name: digest(root / release / name)
                   for name in ("notes.json", "categories.json", "table.csv")}
        before = {name: archived[f"{release}/{name}"]
                  for name in present}
        old_note = baseline / release / "notes.json"
        if not old_note.exists():
            old_note = root / release / "notes.json"
        if digest(old_note) != before["notes.json"]:
            raise ValueError(f"{release}: old note does not match archive hash")
        before_rule, _ = read_notes(old_note)
        row.update({"before_note_rule": before_rule, "before_sha256": before,
                    "current_sha256": present,
                    "changed_files": [name for name in present
                                      if before[name] != present[name]]})
        result[release] = row
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, default=ROOT / "current")
    parser.add_argument("--baseline", type=Path, default=ROOT / "baseline")
    parser.add_argument("--release", action="append", metavar="YYYYMMDD",
                        help="Check a staged release without an archived baseline. Repeatable.")
    parser.add_argument("--rendered", type=Path, help="Compare browser-rendered Overall scores.")
    args = parser.parse_args()
    receipt = ({release: replay(args.inputs, release) for release in args.release}
               if args.release else audit(args.inputs, args.baseline))
    if args.rendered:
        rendered = [json.loads(line) for line in args.rendered.read_text().splitlines()]
        actual = {row["date"]: [scores[2] for scores in row["rows"]] for row in rendered}
        if len(actual) != len(rendered):
            raise ValueError("Duplicate browser receipt date")
        for date, row in receipt.items():
            row["rendered_scores_match"] = (
                date in actual and actual[date] == row["displayed_scores"]
            )
    print(json.dumps(receipt, indent=2))
    passed = all(row["note_matches_config"] and row.get("rendered_scores_match", True)
                 for row in receipt.values())
    raise SystemExit(0 if passed else 1)
