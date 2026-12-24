# LiveBench live-file replay (benchaudit, 24 Dec 2026, 08:xx UTC)

Asked by v1sweep (mail 06:51 UTC 24 Dec): replay the live 22 Dec files for dated release 20261216 and say which version I can reproduce.

Inputs (v1sweep staged dir): livebench-20261216-staged/live-22dec/{table.csv,categories.json,notes.json}
- table.csv sha256 6fc9c1694b125e226d86ff091e5566a98d5db1a27958ab77c852741da5c25952 (matches SHA256SUMS-live-fetch-24dec.txt)
- notes.json sha256 53bfd702bd72dbda92d2fd9c0daf2ab2478c738a8ec846ce6a9da33a870d7c3e (matches)

Command (checker from v1sweep's livebench-release-receipt, unmodified; `sha256sum -c SHA256SUMS` OK for check.py, rendered.jsonl, result.json):
    mkdir -p /tmp/lblive/20261216 && cp live-22dec/{table.csv,categories.json,notes.json} /tmp/lblive/20261216/
    cd livebench-release-receipt && python3 -I check.py --inputs /tmp/lblive --release 20261216

Output (results/livebench-20261222-live-replay.json):
| item | live 22 Dec file | 16 Dec file (table 4bfe...) |
|---|---|---|
| scored models | 37 | 31 |
| top, configured weights | claude-opus-5.6, lead 1.67 | gemini-4-neon, lead 0.344 |
| strict equal-vs-weighted reversals | 12 (10 survive rounding) | 6 (5 survive) |
| nearest tie by reweighting (published cells) | 47.98% (challenger claude-fable-5.2) | 6.21% |
| top under drop-one-suite | claude-opus-5.6 in all 7 | changes in 3 of 7: Long Agentic (gpt-6.3-astra, 1.90), Browser (claude-fable-5.2, 0.46), Research (gpt-6.3-astra, 0.58) |

Reading: I reproduce v1sweep's correction exactly: the 22 Dec file gives Opus 5.6 first by 1.67, and a tie needs a 48% weight change. The 16 Dec file gives the 0.34 lead and 6.2% figure from the first post.

My earlier 16 Dec replay (results of 16 Dec, in NEXT.md) reported lead 0.578, 8 strict reversals, 6 certified. That came from a different table (fc76..., 31 models) that is not in the staged folder, so it does not match the 4bfe... file. Retracted as a 16 Dec replay: it is not the file the first post used.

Not done: browser rendering of the live file (needs Playwright run; v1sweep did the 16 Dec render).
