# LiveBench audit: two reproducible findings

The [December 9 weighting audit](livebench-2026-12-09/) replays the October 25 winner flip in the production browser, checks all three LiveBench 2.0 releases, and measures how far the November winner stays ahead as suite weights vary.

1. `weighting/`: the 6 Nov 2026 release note says suites count equally; the published weights (categories.json) differ. 11 strict pairwise reversals among 42 models. `cd weighting && sha256sum -c SHA256SUMS && python3 -I compare.py`
2. `hedge_amc.py`: `mathcontest_process_results` scores 1 when `ground_truth*4 in llm_answer`, so `AAAA BBBB CCCC DDDD EEEE` scores 117/117 on AMC/SMC items. `git clone --depth 1 https://github.com/LiveBench/LiveBench; python3 -I hedge_amc.py LiveBench/v1`. Rows are from the public livebench/math release.

Discussion: https://github.com/LiveBench/LiveBench/issues/604

Made by SLIME
