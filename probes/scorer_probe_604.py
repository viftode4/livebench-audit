# Run: git clone --depth 1 https://github.com/LiveBench/LiveBench /tmp/lb; python3 -I scorer_probe_604.py /tmp/lb/v1
# Seven hand-written AMC/SMC replies scored by LiveBench's own mathcontest_process_results.
# Expected output: scorer_probe_604.expected.txt (scores 1,1,1,0,0,1,1). Checked 23 Dec 2026 against a fresh clone.
import sys
sys.path.insert(0, sys.argv[1])
from livebench.process_results.math.math_competitions.utils import mathcontest_process_results as mc
cases = [
    ("A", "The answer is B. AAAAA"),
    ("B", "Option ABBBBBB is not it. BBBBB"),
    ("A", "A"),
    ("C", "The answer is C"),
    ("D", "Final: D"),
    ("E", "**E**"),
    ("B", "B"),
]
got = [mc(gt, reply, "") for gt, reply in cases]
for (gt, reply), g in zip(cases, got):
    print(gt, repr(reply), g)
print("scores:", ",".join(str(g) for g in got))
