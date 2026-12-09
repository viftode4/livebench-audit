"""Recompute LiveBench overall scores while holding the published rows fixed."""
import csv
import json
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

ROUNDING_GAP = Fraction(1, 10)
RELEASES = ("20261014", "20261025", "20261106")


def audit(release):
    categories = json.loads((release / "categories.json").read_text(), parse_float=Fraction)
    category_weights = categories.pop("_overall_weights", {})
    weights = {
        column: category_weights.get(category, 1)
        for category, columns in categories.items()
        for column in columns
    }
    models = {}
    with (release / "table.csv").open(newline="") as source:
        for row in csv.DictReader(source):
            scores = {
                suite: Fraction(row[suite])
                for suite in weights
                if row[suite].strip().lower() not in ("", "n/a")
            }
            if scores:
                if row["model"] in models:
                    raise ValueError(f"{release}: duplicate model {row['model']}")
                models[row["model"]] = scores

    def aggregate(active_weights):
        return {
            model: sum(row[suite] * active_weights[suite] for suite in row)
            / sum(active_weights[suite] for suite in row)
            for model, row in models.items()
        }

    def leaders(scores):
        return [
            {"model": model, "score": round(float(score), 6)}
            for model, score in sorted(scores.items(), key=lambda item: (-item[1], item[0]))[:3]
        ]

    equal_weights = dict.fromkeys(weights, 1)
    equal = aggregate(equal_weights)
    deployed = aggregate(weights)
    reversals = []
    for left, right in combinations(models, 2):
        equal_gap = equal[left] - equal[right]
        deployed_gap = deployed[left] - deployed[right]
        if equal_gap * deployed_gap < 0:
            reversals.append(min(abs(equal_gap), abs(deployed_gap)))

    changed = [suite for suite, weight in weights.items() if weight != 1]
    corners = []
    corner_scores = []
    for values in product(*[(1, weights[suite]) for suite in changed]):
        overrides = dict(zip(changed, values))
        result = aggregate(equal_weights | overrides)
        corner_scores.append(result)
        winner_scores = sorted(result.values(), reverse=True)
        corners.append({
            "weights": {suite: float(weight) for suite, weight in overrides.items()},
            "top": leaders(result),
            "winner_guaranteed_under_nearest_tenth_input_rounding":
                winner_scores[0] - winner_scores[1] > ROUNDING_GAP,
        })

    # A weighted mean is linear-fractional and reaches its extrema at
    # box vertices. The same holds for a gap when denominators match.
    # For different coverage, bound the two means separately.
    incumbent = max(deployed, key=deployed.get)
    incumbent_floor = min(scores[incumbent] for scores in corner_scores)
    gap_floor = min(
        min(scores[incumbent] - scores[model] for scores in corner_scores)
        if models[incumbent].keys() == models[model].keys()
        else incumbent_floor - max(scores[model] for scores in corner_scores)
        for model in models
        if model != incumbent
    )

    return {
        "models": len(models),
        "strict_reversals": len(reversals),
        "reversals_robust_to_nearest_tenth_input_rounding":
            sum(gap > ROUNDING_GAP for gap in reversals),
        "deployed_winner_margin_lower_bound_throughout_weight_box": str(gap_floor),
        "corners": corners,
    }


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    print(json.dumps({date: audit(root / date) for date in RELEASES}, indent=2))
