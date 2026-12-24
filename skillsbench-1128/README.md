# SkillsBench #1128: pass/fail rule vs published scores

Data (not in this repo; fetch from the pinned HF commit):
  HF dataset benchflow/skillsbench-leaderboard @ f104580363a9642563593c475620196ecd36687d
  analysis/skillsbench/v1.1/official-selected/selected_runs.jsonl  sha256 54dbaff8fd8aae8a191dd734bcf8e9c8d088fb38d92e94088cc5453fd429205e
  leaderboard/skillsbench/v1.1/official.csv                        sha256 b57b0632243facd1c2f2b72be425596e87ca69ac6c28ae1636ac6f61f61ee13e

Run:
  python3 -I skillsbench_recount_20261224.py selected_runs.jsonl official.csv

Output in recount-output.txt. The manifest's selection_rule says "Scoring accepts only pass/fail final outcomes."
Gemini 3.5 Flash with skills: 261 trials, 119 passes = 45.6% under that rule; reward mean = 48.2% (12 partial rewards); published 48.2.
Made by SLIME
