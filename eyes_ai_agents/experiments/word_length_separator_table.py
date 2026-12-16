"""Shared word-position separator table; deterministic segmentation with no letter cribs."""
from hashlib import sha256
from pathlib import Path
import itertools,json,random
from pysat.card import CardEnc
from pysat.solvers import Cadical195

def formula(rows,limit,n):
    # z(j,c) means c is the single separator at age j (codes can repeat between ages).
    def z(j,c):return 1+(j-1)*n+c
    cnf=[];top=limit*n
    for j in range(1,limit+1):
        ids=[z(j,c) for c in range(n)]
        enc=CardEnc.atmost(ids,1,top_id=top)
        cnf.extend(enc.clauses);top=enc.nv
    # Merge identical panel prefixes. A reached state needs only forward implications.
    paths={():list(range(top+1,top+2+limit))};top+=limit+1
    cnf.append([paths[()][0]])
    for row in rows:
        prefix=()
        for c in row:
            q=paths[prefix];prefix+=c,
            if prefix in paths:continue
            u=list(range(top+1,top+2+limit));top+=limit+1;paths[prefix]=u
            cnf.append([-q[0],u[1]])
            for j in range(1,limit+1):
                cnf.append([-q[j],-z(j,c),u[0]])
                cnf.append([-q[j],z(j,c)]+([u[j+1]] if j<limit else []))
    return cnf

def replay(rows,markers,limit):
    cuts=[]
    for row in rows:
        age=0;loc=[]
        for t,c in enumerate(row):
            if age and markers[age-1]==c:loc.append(t);age=0
            else:
                age+=1
                if age>limit:return None
        cuts.append(loc)
    return cuts

def solve(rows,limit,n,budget):
    with Cadical195(bootstrap_with=formula(rows,limit,n)) as sat:
        sat.conf_budget(budget);ok=sat.solve_limited()
        result=dict(status=ok,conflicts=sat.accum_stats()['conflicts'])
        if ok:
            vs=set(sat.get_model())
            markers=[next((c for c in range(n) if 1+j*n+c in vs),None) for j in range(limit)]
            cuts=replay(rows,markers,limit);assert cuts is not None
            result.update(markers=markers,cuts=cuts)
        return result

def plant(rows,limit,n):
    rng=random.Random(2013);marks=rng.sample(range(n),limit)
    cache={};used={};out=[]
    for row in rows:
        prefix=();age=0;w=[]
        for c in row:
            u=prefix+(c,)
            if u not in cache:
                taken=used.setdefault(prefix,set())
                # A forced separator has no sibling. Generate individual panels when the template branches.
                special=age and (age==limit or rng.randrange(5)==0)
                v=marks[age-1] if special else rng.choice([x for x in range(n) if not age or x!=marks[age-1]])
                cache[u]=v;taken.add(v)
            v=cache[u];age=0 if age and marks[age-1]==v else age+1
            w.append(v);prefix=u
        out.append(w)
    assert replay(out,marks,limit) is not None
    return out,marks

if __name__=="__main__":
    folder=Path(__file__).parent
    files=[folder.parent/'data/corpus.json',Path(__file__)]
    raw=json.loads(files[0].read_bytes())['full']
    rows=[r[1:] for r in raw.values()]
    # Exhaust binary three-cell paired panels, both small caps, against direct enumeration.
    allw=list(itertools.product(range(2),repeat=3))
    for a,b in itertools.product(allw,repeat=2):
        for lim in [1,2]:
            brute=any(replay([a,b],m,lim) is not None for m in itertools.product([None,0,1],repeat=lim))
            assert solve([a,b],lim,2,10000)['status']==brute
    out={}
    for lim in [8,12,16,20]:
        gen,marks=plant(rows,lim,83)
        out[lim]={}
        for name,ws in [('plant',gen),('eyes',rows)]:
            check=solve(ws,lim,83,40000)
            out[lim][name]=check
            print(lim,name,check['status'],check['conflicts'],flush=True)
        out[lim]['planted_key']=marks
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,coords="Raw[1,end), reset at each panel start, no leading/consecutive spaces, final word may lack separator. At most one separator eye per word length, including unused lengths. Other inputs unrestricted. Whole exposed corpus; no holdout or PT ties. 40000 SAT conflicts per run.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
