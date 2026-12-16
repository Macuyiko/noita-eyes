"""Independent word-edge formulation for the guarded reset exclusion."""
from pathlib import Path
from hashlib import sha256
import json
from pysat.card import CardEnc
from pysat.solvers import Cadical195
from word_reset_guard import planted

def solve(rows,budget,pins=()):
    h=max(map(len,rows));n=83;top=2*h*n;cnf=[]
    def L(j,c):return 1+j*n+c
    def M(j,c):return 1+(j+h)*n+c
    def fresh():
        nonlocal top
        top+=1;return top
    for j in range(h):
        if j>0:
            enc=CardEnc.atmost([M(j,c) for c in range(n)],1,top_id=top)
            cnf.extend(enc.clauses);top=enc.nv
        for c in range(n):
            cnf.extend([[-M(j,c),-L(0,c)],[-M(j,c),-L(j,c)]])
            if j+1<h:cnf.extend([[-L(j,c),-L(j+1,c)],[-L(j,c),-M(j+1,c)]])
    for row in rows:
        possible=[fresh() for _ in range(len(row)+1)]
        cnf.extend([[possible[0]],[possible[-1]]])
        for i in range(len(row)):
            prev=L(0,row[i]);options=[]
            for j in range(1,len(row)-i):
                c=row[i+j];e=fresh();nxt=fresh()
                cnf.extend([[-e,prev],[-e,M(j,c)],[-e,possible[i+j+1]],[-nxt,prev],[-nxt,L(j,c)]])
                options.append(e);prev=nxt
            cnf.append([-possible[i],prev,*options])
    for j,c,present in pins:cnf.append([M(j,c) if present else -M(j,c)])
    with Cadical195(bootstrap_with=cnf) as sat:
        sat.conf_budget(budget);ok=sat.solve_limited()
        return dict(status=ok,conflicts=sat.accum_stats()['conflicts'])

if __name__=="__main__":
    folder=Path(__file__).parent
    files=[folder.parent/'data/corpus.json',folder/'word_reset_guard.py',Path(__file__)]
    raw=list(json.loads(files[0].read_bytes())['full'].values());body=[v[1:] for v in raw]
    result={}
    for tag,rows,h in [('plant',planted(body),52),('raw0',raw,51),('raw0',raw,52),('raw1',body,72),('raw1',body,100)]:
        result[tag+str(h)]=solve([r[:h] for r in rows],150000);print(tag,h,result[tag+str(h)],flush=True)
        if tag=='raw1' and result[tag+str(h)]['status'] is False:break
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=result,coords='Same exposed raw0 and raw1 clocks as word_reset_guard, no max word length imposed.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))

