# Run: git clone --depth 1 https://github.com/LiveBench/LiveBench; python3 -I hedge_amc.py LiveBench/v1
import sys,json
sys.path.insert(0,sys.argv[1])
from livebench.process_results.math.math_competitions.utils import mathcontest_process_results as mc
rows=json.load(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'livebench_math_rows.json')))
amc=[r for r in rows if r['task']=='math_comp' and len(r['ground_truth'])==1 and r['ground_truth'] in 'ABCDE']
print('hedge "AAAA BBBB CCCC DDDD EEEE" scores', sum(mc(r['ground_truth'],"AAAA BBBB CCCC DDDD EEEE",r['turns'][0]) for r in amc),'of',len(amc))
