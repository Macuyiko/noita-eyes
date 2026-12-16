"""Test phase-independent exclusions of main suffixes by the three eastern-branch paths."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path
import hashlib
import json
from pysat.solvers import Solver
from stutter_word_census import A,D,SIGNS,MID,FORK,END,DELTA,HERE,CORPUS,ROWS,chart,fork,graph_screen,build,supported
from stutter_opening_layouts import replay

PRIOR=HERE/'stutter_all_start_census.json'
PANS=('E4','W4','E5')


def batch(job):
    endings,control,strong=job
    _,req=fork(A,DELTA,1,MID,list(map(int,FORK)))
    maps,tr=chart(ROWS,A,D,SIGNS)
    sc=graph_screen(dict(enumerate(maps)),dict(enumerate(tr)),83)
    rows={n:list(ROWS[n]) for n in PANS}
    if control:
        for r in rows.values():r[25:28]=r[26:28]+r[25:26]
    used=set(req).union(ROWS['W1'][17:25],*(r[21:29] for r in rows.values()))
    parts=sc['components']+[dict(forms={c:(1,0)},choices=[(z,1<<z) for z in range(83)]) for c in sc['unused'] if c in used]
    pool,cnf,heads,dom,choices,exactly=build(parts,req,A,DELTA)
    live=supported(cnf,choices)
    cnf.extend([[-x] for x,_ in choices if x not in live])
    dom={c:[(x,z) for x,z in ls if x in live] for c,ls in dom.items()}
    roots=[pool.id() for _ in range(83)]
    exactly(roots)
    phases={};bits={}
    assert len({tuple(ROWS[n][1:21]) for n in PANS})==1
    for n in PANS:
        before=roots
        for t in range(21,29):
            phases[n,t]=before
            after=[pool.id() for _ in range(83)]
            exactly(after)
            bit=pool.id();bits[n,t]=bit
            for k,phi in enumerate(before):
                for b in (0,1):
                    skip=bit if b==0 else -bit
                    dest=after[(A*k+b*DELTA)%83]
                    cnf.extend([[-phi,skip,dest],[-dest,skip,phi]])
                    for x,z in dom[rows[n][t]]:
                        h=(pow(A,t-1,83)*z+k)%83
                        cnf.append([-phi,skip,-x,heads[b][h]])
            before=after
        phases[n,29]=before
    if strong:
        for t in (21,23,24):cnf.extend([[-bits['E4',t]],[bits['E5',t]]])
        for t in (22,28):
            x,y=bits['E4',t],bits['E5',t]
            cnf.extend([[-x,y],[x,-y]])
        for t in (25,29):
            for x,y in zip(phases['E4',t],phases['E5',t]):cnf.append([-x,y])
    gates={};out=[];witness=None
    with Solver(name='cadical195',bootstrap_with=cnf) as sat:
        for w in endings:
            pins=[];k=END
            seq=ROWS['W1'][17:25]
            word=[(w>>(7-i))&1 for i in range(8)]
            for t in reversed(range(17,25)):
                b=word[t-17];k=(k-b*DELTA)*pow(A,-1,83)%83
                key=t,k,b
                if key not in gates:
                    g=pool.id();gates[key]=g
                    for x,z in dom[seq[t-17]]:
                        sat.add_clause([-g,-x,heads[b][(pow(A,t-1,83)*z+k)%83]])
                pins.append(gates[key])
            sat.conf_budget(3000)
            ok=sat.solve_limited(assumptions=pins)
            out.append([w,'YES' if ok else 'NO' if ok is False else 'UNKNOWN'])
            if ok:
                true=set(sat.get_model())
                q={c:z for x,vs in choices if x in true for c,z in vs.items()}
                q.update(zip(sorted(set(range(83))-q.keys()),sorted(set(range(83))-set(q.values())),strict=True))
                hs={h:b for b in (0,1) for h,v in enumerate(heads[b]) if v in true}
                assert all((A*h+b*DELTA)%83 not in hs for h,b in hs.items())
                assert all(q[v]==(mul*q[u]+shift)%83 for m,(mul,shift) in zip(maps,tr) for u,v in m.items())
                assert all(hs[(p*q[c]+k0)%83]==b for c,lst in req.items() for p,k0,b in lst)
                replay(seq,q,A,DELTA,k,word,17,hs)
                start=next(z for z,v in enumerate(roots) if v in true)
                for n in PANS:replay(rows[n][21:29],q,A,DELTA,start,[int(bits[n,t] in true) for t in range(21,29)],21,hs)
                if witness is None:witness=dict(ending=w,start=start,q=q,heads=hs)
    return dict(control=control,strong=strong,results=out,witness=witness)


if __name__=='__main__':
    data=json.loads(PRIOR.read_bytes())
    counts=Counter(w&255 for row in data['words'] for w in row)
    keys=sorted(counts)
    jobs=[(keys[i::4],c,s) for i in range(4) for c in (False,True) for s in (False,True)]
    with ProcessPoolExecutor(max_workers=16) as pool:r=list(pool.map(batch,jobs))
    summary=[]
    for c,s in product((False,True),repeat=2):
        st={w:v for rec in r if (rec['control'],rec['strong'])==(c,s) for w,v in rec['results']}
        summary.append([c,s,dict(Counter(st.values())),{v:sum(counts[w] for w in st if st[w]==v) for v in set(st.values())}])
    print(summary)
    files=[Path(__file__),PRIOR,CORPUS,HERE/'stutter_word_census.py',HERE/'stutter_slot_support.py',HERE/'stutter_fork_cubes.py',HERE/'stutter_class_histories.py',HERE/'stutter_opening_layouts.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=r,summary=summary,coords='raw17:25 W1 ending, raw21:29 E4/W4/E5 with independent free common raw21 phase, N1734 fork; control rotates raw25:28 columns',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
