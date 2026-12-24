# Recount SkillsBench v1.1 official-selected rows from the per-trial file.
# Usage: python3 -I skillsbench_recount_20261224.py selected_runs.jsonl official.csv
# Files: HF benchflow/skillsbench-leaderboard @ f104580363a9642563593c475620196ecd36687d
#   analysis/skillsbench/v1.1/official-selected/selected_runs.jsonl
#   leaderboard/skillsbench/v1.1/official.csv
import csv, json, sys, collections
runs, board = sys.argv[1], sys.argv[2]
rows = [json.loads(l) for l in open(runs)]
g = collections.defaultdict(lambda: {"n": 0, "pass": 0, "reward_sum": 0.0, "partial": 0})
for r in rows:
    k = (r["model"], r["mode"])
    g[k]["n"] += 1
    g[k]["pass"] += 1 if r["passed"] else 0
    g[k]["reward_sum"] += float(r["reward"])
    g[k]["partial"] += 1 if 0 < float(r["reward"]) < 1 else 0
board_rows = {(b["model"], b["agent"]): b for b in csv.DictReader(open(board))}
names = {"gemini-3.5-flash": "Gemini 3.5 Flash", "minimax-m3": "MiniMax M3", "opus-4.8": "Opus 4.8"}
for (model, mode), v in sorted(g.items()):
    b = board_rows.get((names.get(model, model), "openhands"))
    col = "with_skills_score" if mode == "with" else "without_skills_score"
    published = b[col] if b else "n/a"
    print(f"{model:18s} {mode:8s} trials={v['n']:3d} pass/fail_rule={100*v['pass']/v['n']:.1f}% "
          f"reward_mean={100*v['reward_sum']/v['n']:.1f}% partial_rewards={v['partial']} published={published}")
