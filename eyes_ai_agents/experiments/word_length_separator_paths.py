"""Path encoding: select entire words; each potential word decides both hits and preceding misses."""
import json,itertools
from hashlib import sha256
from pathlib import Path
from pysat.card import CardEnc
from pysat.solvers import Cadical195
from word_length_separator_table import replay,plant

def build(rows,L,n):
    top=L*n;cnf=[]
    def z(age,c):return 1+(age-1)*n+c
    for j in range(1,L+1):
        enc=CardEnc.atmost([z(j,c) for c in range(n)],1,top_id=top)
        cnf.extend(enc.clauses);top=enc.nv
    for row in rows:
        # s_i means i is the first letter after a separator (or panel start).
        nrow=len(row);start=top+1;top+=nrow+1
        arrive=[[] for _ in range(nrow+1)]
        cnf.append([start])
        for i in range(nrow):
            options=[]
            for j in range(1,min(L,nrow-i-1)+1):
                top+=1;e=top;options.append(e);arrive[i+j+1].append(e)
                cnf.extend([[-e,start+i],[-e,start+i+j+1],[-e,z(j,row[i+j])]])
                for age in range(1,j):cnf.append([-e,-z(age,row[i+age])])
            if nrow-i<=L:
                top+=1;e=top;options.append(e);cnf.append([-e,start+i])
                for age in range(1,nrow-i):cnf.append([-e,-z(age,row[i+age])])
            cnf.append([-(start+i),*options])
            if nrow-i>L:cnf.append([-(start+i),*[z(age,row[i+age]) for age in range(1,L+1)]])
        for i in range(1,nrow+1):cnf.append([-(start+i),*arrive[i]])
    return top,cnf

def solve(rows,L,n,budget):
    _,cnf=build(rows,L,n)
    with Cadical195(bootstrap_with=cnf) as sat:
        sat.conf_budget(budget);ok=sat.solve_limited()
        ans=dict(status=ok,conflicts=sat.accum_stats()['conflicts'])
        if ok:
            vs=set(sat.get_model())
            m=[next((c for c in range(n) if 1+j*n+c in vs),None) for j in range(L)]
            assert replay(rows,m,L) is not None
            ans['markers']=m
        return ans

if __name__=="__main__":
    folder=Path(__file__).parent
    files=[folder.parent/"data/corpus.json",folder/"word_length_separator_table.py",Path(__file__)]
    raw=json.loads(files[0].read_bytes())['full'];rows=[r[1:] for r in raw.values()]
    for a,b in itertools.product(itertools.product(range(2),repeat=3),repeat=2):
        for L in [1,2]:
            brute=any(replay([a,b],m,L) is not None for m in itertools.product([None,0,1],repeat=L))
            assert solve([a,b],L,2,10000)['status']==brute
    out={}
    for L in [8,9,10,12]:
        out[L]={}
        for name,ws in [('plant',plant(rows,L,83)[0]),('eyes',rows)]:
            out[L][name]=solve(ws,L,83,100000)
            print(L,name,out[L][name]['status'],out[L][name]['conflicts'],flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,coords='Common raw1 reset, full 1027, L=max nonseparator count, no leading or consecutive separator, incomplete final word permitted; 100000 conflicts per case.',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
