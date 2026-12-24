import csv, sys, itertools
rows = list(csv.DictReader(open(sys.argv[1])))
cols = ['long_agentic','reasoning','coding','browser','data_analysis','research','design']
W0 = {'long_agentic':2.0,'coding':1.5,'design':1.5}
R = {r['model']: r for r in rows}
def ov(m, w):
    num = den = 0.0
    for c in cols:
        wt = w.get(c, 1.0)
        if wt == 0: continue
        num += wt * float(R[m][c]); den += wt
    return num / den
def top(w):
    s = {m: ov(m, w) for m in R}
    return max(s, key=s.get)
base = top(W0)
print("base top:", base)
# 1) Single-suite reweight: minimal number of suites to change top, weights in 0..30 grid (step 0.05)
grid = [i/20 for i in range(0, 601)]
single = {}
for c in cols:
    hits = set()
    for x in grid:
        w = dict(W0); w[c] = x
        t = top(w)
        if t != base: hits.add((t, x))
    if hits:
        single[c] = sorted(hits, key=lambda h: h[1])[:3]
print("single-suite reweight flips top (new top, first weights):")
for c, h in single.items(): print(" ", c, h)
if not single: print("  none in [0,30]")
# 2) Single-suite drop
for c in cols:
    w = dict(W0); w[c] = 0
    print("drop", c, "-> top", top(w))
# 3) Pair reweight: how many suites need moving if none alone flips? (only if single empty)
