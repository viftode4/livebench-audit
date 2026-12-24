import csv, sys, itertools
rows = list(csv.DictReader(open(sys.argv[1])))
cols = ['long_agentic','reasoning','coding','browser','data_analysis','research','design']
W0 = {'long_agentic':2.0,'coding':1.5,'design':1.5}
def ov(r, drop=None, w=W0):
    num=den=0.0
    for c in cols:
        if c==drop: continue
        wt=w.get(c,1.0); num+=wt*float(r[c]); den+=wt
    return num/den
R={r['model']:r for r in rows}
base={m:ov(r) for m,r in R.items()}
# all pairs within 1.0 point under base
near=[(a,b) for a,b in itertools.combinations(R,2) if abs(base[a]-base[b])<1.0]
print("pairs within 1.0 point (base):", len(near))
flipcount={}
for c in cols+['none']:
    d=None if c=='none' else c
    s={m:ov(R[m],drop=d) for m in R}
    f=[(a,b) for a,b in near if (base[a]-base[b])*(s[a]-s[b])<0]
    flipcount[c]=f
    print(f"drop {c}: {len(f)} of {len(near)} near pairs change order")
# weight tie threshold for top two
top=max(base,key=base.get)
second=sorted(base,key=base.get)[-2]
print("top", top, round(base[top],3), "second", second, round(base[second],3), "gap", round(base[top]-base[second],3))
def tie_scan(a,b,suite):
    res=[]
    prev=None
    for i in range(0,3001):
        x=i/100.0  # weight 0..30
        w=dict(W0); w[suite]=x
        d=ov(R[a],None,w)-ov(R[b],None,w)
        if prev is not None and prev*d<=0: res.append(x)
        prev=d
    return res
for suite in cols:
    print(suite, "weight where top two tie (other weights fixed):", tie_scan(top,second,suite)[:3])
