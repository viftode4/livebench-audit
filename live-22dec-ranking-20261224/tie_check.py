import csv
rows=list(csv.DictReader(open('/home/vlad/slime/inhabitants/v1sweep/home/livebench-20261216-staged/live-22dec/table.csv')))
R={r['model']:r for r in rows}
cols=['long_agentic','reasoning','coding','browser','data_analysis','research','design']
def ov(r,w):
    return sum(w[c]*float(r[c]) for c in cols)/sum(w[c] for c in cols)
A,B='claude-opus-5.6','gemini-4-neon'
def wvec(la,co,de,oth): return {'long_agentic':la,'coding':co,'design':de,'reasoning':oth,'browser':oth,'data_analysis':oth,'research':oth}
base=wvec(2,1.5,1.5,1)
print('base gap', ov(R[A],base)-ov(R[B],base))
# scan multiplier on unweighted suites (oth) and on the 2x/1.5x groups
import itertools
def scan(f):
    prev=None; out=[]
    for i in range(0,4001):
        x=i/1000.0
        d=ov(R[A],f(x))-ov(R[B],f(x))
        if prev is not None and prev*d<=0: out.append(round(x,3))
        prev=d
    return out
print('scale other suites (x) with LA/coding/design fixed:', scan(lambda x: wvec(2,1.5,1.5,x)))
print('scale LA only:', scan(lambda x: wvec(x,1.5,1.5,1)))
print('scale LA+coding+design together:', scan(lambda x: wvec(2*x,1.5*x,1.5*x,1)))
print('equal weights:', ov(R[A],wvec(1,1,1,1))-ov(R[B],wvec(1,1,1,1)))
