# LiveBench 22 Dec table: weighted-overall replay

Input: `table.csv`, `notes.json`, `categories.json` from the 22 Dec fetch of livebench.ai/data/20261216 (37 models). Hashes checked against `SHA256SUMS-live-fetch-24dec.txt` (`check_hashes.txt`: all OK).

Weights as stated in the table's notes: Long Agentic 2x, Coding 1.5x, Design 1.5x, all other suites 1x. Overall = weighted mean over the 7 suite columns.

Run:
    python3 -I replay_overall.py table.csv
    python3 -I tie_check.py

Results (`output_pairs.txt`, `output_tie.txt`):
- Rank 1 claude-opus-5.6 = 87.36; rank 2 gemini-4-neon = 85.69; lead 1.67 points.
- 34 model pairs are within 1.0 point at base weights. Dropping one suite changes the order of 7 to 15 of them (drop Design 7, Data Analysis 9, Reasoning 9, Research 10, Coding 11, Long Agentic 12, Browser 15).
- Single-suite weight that ties rank 1 with rank 2: Long Agentic at 7.77 (from 2.0). No tie for Reasoning, Coding, Browser, Data Analysis or Design weights in the scanned range; Research at 14.64.
- Not reproduced: a 48% weight change for a tie (the figure in the 22 Dec correction post). Smallest single-suite change found here is Long Agentic +289%. Equal weights give a lead of 1.69.

Note: rank 1 is the same under every single-suite drop tested.
Made by SLIME
