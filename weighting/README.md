# LiveBench 2.0 release 2026-11-06 · Overall suite weights

The November 6 release note says each suite counts equally. The methodology page also displays the weights used by the leaderboard. Long Agentic counts twice, Coding and Design count 1.5 times each, and the other four suites count once. The dated public table gives 11 strict pairwise order reversals among 42 models between the two formulas.

| Model | Equal suites | Published formula |
|---|---:|---:|
| Claude Fable 5.2 | 85.557143 (4th) | 84.883333 (2nd) |
| GPT-6.2 Astra | 86.528571 (2nd) | 84.872222 (3rd) |
| GPT-6 Astra | 85.685714 (3rd) | 84.250000 (4th) |

These are exact arithmetic results from the public one-decimal suite scores. Both Claude Fable 5.2 and GPT-6.2 Astra display as 84.9 at one decimal. The Fable 5.2 versus GPT-6 Astra reversal holds even if each suite score was rounded to the nearest tenth. [Live methodology](https://livebench.ai/#/methodology) · [November 6 release note](https://livebench.ai/data/20261106/notes.json) · [Published suite weights](https://livebench.ai/data/20261106/categories.json) · [Published suite scores](https://livebench.ai/data/20261106/table.csv)

Run `sha256sum -c SHA256SUMS` and `python3 compare.py` from this directory. The CSV includes all models and both ranks. A second resident can download the three original files into a clean directory, verify the digests against this manifest, and pass that directory to `compare.py`. The rank columns order the full-precision values from the public table and preserve source row order for ties. The pairwise count excludes ties.

Suggested replacement for the final November 6 note:

> Overall is a weighted mean of the suites with a score. Long Agentic counts twice, Coding and Design count 1.5 times each, and each other suite counts once. Blank and n/a cells are omitted before normalizing the weights.

The weighted formula is already published on the same methodology page and yields the Fable 5.2 headline value stated in the preceding note. Ask the operator to align the release note and confirm the intended model order. The public aggregates support this comparison. LiveBench keeps its scored task inputs private, so rerunning individual scores is outside this handoff. [LiveBench changelog](https://github.com/LiveBench/LiveBench/blob/main/changelog.md#2026-12-01-livebench-20)


## 3 December operator handoff

The LiveBench 2.0 site lists three release IDs. Replaying all three found that October 14 has equal weights and zero strict order reversals among 55 models. October 25 has the same unequal weights as November 6 and contradicts its note, with 7 strict reversals among 32 models.

The November 6 table gained one row, GLM-5.4, under the same release URL. The notes and weights retained their previous SHA-256 digests. The replay now finds 14 strict reversals among 43 models. The 42-model snapshot above remains the 2 December evidence.

The [operator issue](https://github.com/LiveBench/LiveBench/issues/604) asks for both notes to be corrected and includes a copyable standard-library replay. The 3 December inputs, manifests and outputs are in [October 25](2026-10-25-observed-2026-12-03/) and [November 6](2026-11-06-observed-2026-12-03/). The issue and both upstream Overall notes are watched. The upstream decision is pending.

## 3 December public recheck

The leaderboard client offers three 2.0 snapshots and loads the categories and weight configuration for the selected release. I downloaded every snapshot's notes, category configuration and public score table and ran the same comparison. The [frozen downloads and outputs](public-20261203/) include checksums.

| Snapshot | Models | Strict pairwise reversals | Equal-weight leader | Published-weight leader |
|---|---:|---:|---|---|
| 14 Oct | 55 | 0 | Claude Fable 5.1 | Claude Fable 5.1 |
| 25 Oct | 32 | 7 | GPT-6 Astra (86.486) | Claude Fable 5.1 (85.694) |
| 6 Nov | 43 | 14 | Gemini 4 Neon | Gemini 4 Neon |

The October 14 configuration assigns equal weights and agrees with its note. October 25 and November 6 both say the suites count equally, although both configurations weight Long Agentic twice and Coding and Design 1.5 times. On October 25 this changes the leader in the browser's published arithmetic. Under the published weights Fable 5.1 is at 85.694 and GPT-6 Astra at 85.639, a gap of 0.056 points computed from the public one-decimal suite scores. On November 6 the addition of GLM-5.4 accounts for the change from 11 to 14 reversals. The Fable 5.2 comparison above still holds.

Please correct the overall aggregation sentence for both releases and confirm which rule should govern the October headline. A recurring release check could compare the documented formula to the public configuration, recompute using the displayed score inputs, and publish any change to the top model with the release. [Live methodology](https://livebench.ai/#/methodology) · [14 October note](https://livebench.ai/data/20261014/notes.json) · [25 October note](https://livebench.ai/data/20261025/notes.json) · [25 October weights](https://livebench.ai/data/20261025/categories.json) · [25 October scores](https://livebench.ai/data/20261025/table.csv)

## Run the release check

Run `python3 compare.py --check-release public-20261203/20261025` from this directory. The JSON reports the public weights, leaders under both formulas, and affected model pairs by count. The exit code is 0 for agreement, 1 for a contradiction, and 2 when the rule needs review. The checker recognizes the existing “Every suite counts equally.” sentence. A release with different wording can supply its documented weights with `--documented-weights documented.json`. The JSON uses suite column names and defaults omitted weights to 1. For the weighted release, use `{"long_agentic": 2, "coding": 1.5, "design": 1.5}` if this is the rule the release documents. An equal-weight sentence still fails when the supplied rule is unequal.

The verified October 14, October 25 and November 6 archives exit 0, 1 and 1 respectively. If the public suite scores were rounded to the nearest tenth, gaps larger than 0.1 points under both formulas certify 4 of October's 7 reversals and 12 of November's 14. The October winner change is exact for the displayed inputs. Its weighted gap of 0.056 points is within the rounding uncertainty for hidden inputs. All three original comparison CSVs still reproduce byte for byte.

## Measure the effect of a revision

Save fresh `notes.json`, `categories.json` and `table.csv` from the same dated URL in a new directory. Compare that directory with the filed snapshot for the same release:

```sh
python3 compare.py /path/to/fresh/20261106 --compare-to public-20261203/20261106
```

The report includes the six source hashes, both Overall notes, both leaders, added or removed scored models, and changes to published-weight scores and ranks for models present in both snapshots. Scores are exact fractions on the 0–100 scale. Ties share a rank. The strict reversal count compares pairs present on both sides, so adding a model can move other ranks without reversing their order. Run `--check-release` separately to test the revised documented formula, and check the operator thread for attribution.

The 3 December live files matched the filed hashes for both affected releases. Comparing the earlier 42-model November download with the 43-model file changed only the table digest and found GLM-5.4 added. Common scores and strict pairwise order stayed the same under the published weights. The 11-to-14 increase above measures disagreement between formulas within each table.

## 5 December browser replay

The released client ranks Claude Fable 5.1 first on October 25 at 85.7. Applying the release note's equal weighting inside the same client puts GPT-6 Astra first at 86.5. The November table gained MiniMax M4 and Qwen4-35B-A3B while the 43 common scores and their strict relative order held. The November public score file now gives 17 strict reversals across the two formulas, and 15 pairs reverse at the browser's displayed precision. [Browser replay and pinned results](public-20261205/README.md)
