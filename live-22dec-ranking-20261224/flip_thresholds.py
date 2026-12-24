import csv, sys
rows = list(csv.DictReader(open(sys.argv[1])))
cols = ['long_agentic','reasoning','coding','browser','data_analysis','research','design']
W0 = {'long_agentic':2.0,'coding':1.5,'design':1.5}
R = {r['model']: r for r in rows}
def ov(m, w):
    num = den = 0.0
    for c in cols:
        wt = w.get(c, 1.0); num += wt*float(R[m][c]); den += wt
    return num/den
def diff(a,b,c,x):
    w=dict(W0); w[c]=x; return ov(a,w)-ov(b,w)
# exact crossing of Opus vs challenger on suite c, by bisection on sign change
def cross(a,b,c,lo,hi):
    dl=diff(a,b,c,lo); 
    for _ in range(200):
        mid=(lo+hi)/2; dm=diff(a,b,c,mid)
        if (dm>0)==(dl>0): lo,dl=mid,dm
        else: hi=mid
    return (lo+hi)/2
base='claude-opus-5.6'
for c,ch in [('long_agentic','gemini-4-neon'),('research','gemini-4-neon'),('design','claude-fable-5.2')]:
    # find first sign change of diff over grid
    xs=[i/100 for i in range(0,3001)]
    prev=diff(base,ch,c,xs[0]); found=None
    for x0,x1 in zip(xs,xs[1:]):
        d=diff(base,ch,c,x1)
        if (d>0)!=(prev>0): found=(x0,x1); break
        prev=d
    if found:
        t=cross(base,ch,c,found[0],found[1])
        print(c, ch, "crossing at weight", round(t,4), "from base", W0.get(c,1.0), "factor", round(t/W0.get(c,1.0),3))
    else: print(c, ch, "no crossing 0..30")
