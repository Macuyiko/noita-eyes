"""Incremental tests of physically realizable main words across shared branches."""
import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from itertools import chain
from pathlib import Path
from pysat.solvers import Solver
from stutter_word_census import A,D,SIGNS,MID,FORK,END,DELTA,START,HERE,CORPUS,ROWS,chart,fork,graph_screen,build,supported
from stutter_opening_layouts import replay
from stutter_card18_joint import NAMES

PRIOR=HERE/'stutter_word_census.json'


def screen(job):
    words,control=job
    _,req=fork(A,DELTA,1,MID,list(map(int,FORK)))
    maps,tr=chart(ROWS,A,D,SIGNS)
    sc=graph_screen(dict(enumerate(maps)),dict(enumerate(tr)),83)
    rows={n:list(v) for n,v in ROWS.items()}
    if control:
        for i,n in enumerate(NAMES):rows[n][25:]=ROWS[NAMES[(i+1)%6]][25:]
    used=set(req).union(*(r[1:26] for r in rows.values()))
    parts=sc['components']+[dict(forms={c:(1,0)},choices=[(z,1<<z) for z in range(83)]) for c in sc['unused'] if c in used]
    pool,cnf,heads,dom,choices,exactly=build(parts,req,A,DELTA)
    live=supported(cnf,choices)
    cnf.extend([[-x] for x,_ in choices if x not in live])
    dom={c:[(x,z) for x,z in ls if x in live] for c,ls in dom.items()}
    paths={():{START:pool.id()}}
    cnf.append([paths[()][START]])
    selectors={}
    bits={}
    for t in range(1,26):
        for name in NAMES:
            row=rows[name]
            path=tuple(row[1:t+1])
            if path in paths:continue
            before=paths[path[:-1]]
            after={v:pool.id() for v in sorted({(A*k+b*DELTA)%83 for k in before for b in (0,1)})}
            exactly(list(after.values()))
            paths[path]=after
            bit=pool.id();bits[path]=bit
            active=pool.id();selectors[path]=active
            for k,phi in before.items():
                for b in (0,1):
                    skip=bit if b==0 else -bit
                    dest=after[(A*k+b*DELTA)%83]
                    cnf.extend([[-phi,skip,dest],[-dest,skip,phi]])
                    for x,z in dom[row[t]]:
                        h=(pow(A,t-1,83)*z+k)%83
                        cnf.append([-active,-phi,skip,-x,heads[b][h]])
    def selected(caps):
        return sorted({selectors[tuple(rows[n][1:t+1])] for n,cap in caps.items() for t in range(1,cap+1)})
    capslist=[{'W2':13,'E3':24,'W3':25},{n:25 for n in NAMES}]
    configs=[selected(caps) for caps in capslist]
    records=[];witnesses=[]
    with Solver(name='cadical195',bootstrap_with=cnf) as sat:
        gates={}
        for word in words:
            k=START;pins=[]
            for i,(cb,c) in enumerate(zip(word,rows['W1'][1:25])):
                b=int(cb);prefix=tuple(rows['W1'][1:i+2])
                if prefix in bits:pins.append(bits[prefix] if b else -bits[prefix])
                name=i,k,b
                if name not in gates:
                    g=pool.id();gates[name]=g
                    for x,z in dom[c]:sat.add_clause([-g,-x,heads[b][(pow(A,i,83)*z+k)%83]])
                pins.append(gates[name])
                k=(A*k+b*DELTA)%83
            assert k==END
            decisions=[]
            for level,active in enumerate(configs):
                sat.conf_budget(1800)
                ok=sat.solve_limited(assumptions=pins+active)
                decisions.append('YES' if ok else 'NO' if ok is False else 'UNKNOWN')
                if ok:
                    true=set(sat.get_model())
                    q={c:z for x,vs in choices if x in true for c,z in vs.items()}
                    q.update(zip(sorted(set(range(83))-q.keys()),sorted(set(range(83))-set(q.values())),strict=True))
                    hs={h:b for b in (0,1) for h,v in enumerate(heads[b]) if v in true}
                    assert all((A*h+b*DELTA)%83 not in hs for h,b in hs.items())
                    assert all(q[v]==(mul*q[u]+shift)%83 for m,(mul,shift) in zip(maps,tr) for u,v in m.items())
                    assert all(hs[(p*q[c]+k)%83]==b for c,lst in req.items() for p,k,b in lst)
                    replay(rows['W1'][1:25],q,A,DELTA,START,list(map(int,word)),1,hs)
                    for n,stop in (capslist[level]|{'E1':28,'W1':28,'E2':33}).items():
                        k=START;seq=rows[n][1:stop+1];bs=[]
                        for i,c in enumerate(seq):
                            h=(pow(A,i,83)*q[c]+k)%83
                            b=hs[h];bs.append(b);k=(A*k+b*DELTA)%83
                        replay(seq,q,A,DELTA,START,bs,1,hs)
                    if level==1 or not witnesses:witnesses.append(dict(word=word,level=level,q=q,heads=hs))
                if ok is False:break
            records.append([word,decisions])
    return dict(control=control,records=records,witnesses=witnesses)


if __name__=='__main__':
    data=json.loads(PRIOR.read_bytes())
    # Full lexicographic census, with identical partitioning for displaced continuations.
    words=data['words']
    jobs=[(words[i::8],control) for i in range(8) for control in (False,True)]
    with ProcessPoolExecutor(max_workers=16) as pool:r=list(pool.map(screen,jobs))
    from collections import Counter
    print([(c,Counter(tuple(dec) for job in r if job['control']==c for _,dec in job['records'])) for c in (False,True)])
    files=[Path(__file__),CORPUS,PRIOR,HERE/'stutter_word_census.py',HERE/'stutter_card18_joint.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=r,coords='raw1:25 main, then W2 through 13 E3 through 24 W3 through 25, all six through 25; same fitted fork',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

