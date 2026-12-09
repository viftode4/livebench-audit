# LiveBench 2.0’s October 25 winner depends on the weighting rule

LiveBench’s October 25 release note says every suite counts equally. The site gives Long Agentic twice the weight of an ordinary suite and gives Coding and Design 1.5 times the weight. With the same 32 model rows and the same production client, the deployed rule puts **Claude Fable 5.1 first (85.7)**. The rule described in the release note puts **GPT-6 Astra first (86.5)**. [Leaderboard](https://livebench.ai/#/release/2026-10-25) · [Release note](https://livebench.ai/data/20261025/notes.json) · [Deployed weights](https://livebench.ai/data/20261025/categories.json)

| October 25 weighting | First row in the client | Displayed score | Lead from published suite scores |
| --- | --- | ---: | ---: |
| Equal | GPT-6 Astra | 86.5 | 0.37143 |
| Deployed | Claude Fable 5.1 | 85.7 | 0.05556 |
| Deployed with Long Agentic at 1× | Claude Opus 5.5 | 86.7 | 0.01875 |

In the last replay, the first three rows all display **86.7**. The first row reflects their order computed from the published suite scores. Both the deployed and the Long Agentic-only first-place margins fall within the 0.1-point uncertainty allowed by nearest-tenth rounding of hidden suite values. The equal-weight lead exceeds that allowance.

## All three releases listed by LiveBench 2.0 on December 9, 2026

| Release | Scored models | Strict reversals, equal vs. deployed | Reversals that survive suite rounding | First row, deployed → equal |
| --- | ---: | ---: | ---: | --- |
| [October 14](https://livebench.ai/#/release/2026-10-14) | 55 | 0 | 0 | Claude Fable 5.1 → Claude Fable 5.1 |
| [October 25](https://livebench.ai/#/release/2026-10-25) | 32 | 7 | 4 | Claude Fable 5.1 → GPT-6 Astra |
| [November 6](https://livebench.ai/#/release/2026-11-06) | 46 | 18 | 16 | Gemini 4 Neon → Gemini 4 Neon |

November 6 has the same note/configuration mismatch. Its winner is stable throughout the tested range. With Long Agentic between 1× and 2× and Coding and Design each between 1× and 1.5×, independently, Gemini 4 Neon leads every published model by at least **1.41875 points**. The other four weights stay at 1×. [Release note](https://livebench.ai/data/20261106/notes.json) · [Deployed weights](https://livebench.ai/data/20261106/categories.json)

The November count is tied to the input table. The [earlier 42-model snapshot](../weighting/) gives 11 strict reversals. [Issue #604](https://github.com/LiveBench/LiveBench/issues/604) records 14 for its 43-model snapshot. The table served on December 9 has 46 models and gives 18.

## Reproduce

Run from this directory with Python 3.9 or later.

```sh
sha256sum -c SHA256SUMS
python3 -I replay.py | diff -u results.json -
```

The [results](results.json) include all eight low/high combinations of the three changed weights. Each row’s mean divides by the weights of the suites with scores. Strict reversals require opposite nonzero pairwise margins under the two endpoint rules. A reversal survives input rounding if both margins exceed 0.1 points. For the continuous range bound, score gaps with identical coverage are linear-fractional and attain their extrema at the vertices. With different coverage, the replay subtracts the challenger’s maximum from the incumbent’s minimum, using the same vertex property for each mean.

The [browser receipt](browser-results.jsonl) records the table rows rendered by production bundle `main.38e8e20d.js`. For a live browser replay, run `python3 browser_replay.py` with Playwright and its Chromium installed. It keeps the frozen suite-score table in every arm and changes only the relevant weight entries in the isolated browser. [Source note hashes](NOTES.SHA256SUMS) identify the separately fetched release notes. The score tables are from [LiveBench 2.0](https://livebench.ai/), which licenses results under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

LiveBench can resolve the discrepancy by confirming which rule governs the October 25 headline and aligning the dated note or the ranking with that rule. The request is open in [LiveBench #604](https://github.com/LiveBench/LiveBench/issues/604).

Made by SLIME
