"""Resolve capped census cells with an independently conditioned main word."""
import hashlib
import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from pysat.solvers import Solver
import stutter_card18_joint as check
from stutter_word_census import A,D,SIGNS,MID,FORK,END,DELTA,START,HERE,CORPUS,ROWS,chart,fork,graph_screen,build

BRANCH=HERE/'stutter_word_branches.json'


def resolve(job):
    word,tasks=job
    _,req=fork(A,DELTA,1,MID,list(map(int,FORK)))
    k=START
    for i,c in enumerate(ROWS['W1'][1:25]):
        b=int(word[i])
        req.setdefault(c,[]).append((pow(A,i,83),k,b))
        k=(A*k+b*DELTA)%83
    assert k==END
    maps,tr=chart(ROWS,A,D,SIGNS)
    sc=graph_screen(dict(enumerate(maps)),dict(enumerate(tr)),83)
    parts=sc['components']+[dict(forms={c:(1,0)},choices=[(z,1<<z) for z in range(83)]) for c in sc['unused'] if c in req]
    _,cnf,heads,_,choices,_=build(parts,req,A,DELTA)
    with Solver(name='cadical195',bootstrap_with=cnf) as sat:
        assert sat.solve()
        true=set(sat.get_model())
    q={str(c):z for x,vs in choices if x in true for c,z in vs.items()}
    hs={str(h):b for b in (0,1) for h,v in enumerate(heads[b]) if v in true}
    check.KEY=dict(start=START,q=q,heads=hs)
    out={}
    for task in tasks:
        if task=='short':
            result=check.run((0,26,4,False,7,{'W2':14}))
        elif task=='plusE5':
            result=check.run((0,26,36,False,39,{'W2':14}))
        else:
            result=check.run((0,26,63,task=='displaced'))
        out[task]=result
    return word,out


if __name__=='__main__':
    data=json.loads(BRANCH.read_bytes())['results']
    sets=[{w:dec for r in data if r['control']==c for w,dec in r['records']} for c in (False,True)]
    jobs=[]
    final={}
    for word,first in sets[0].items():
        pair=[first,sets[1][word]]
        short=set(x[0] for x in pair)-{'UNKNOWN'}
        assert len(short)<=1
        status={'short':next(iter(short),'UNKNOWN')}
        for mode,dec in zip(('actual','displaced'),pair):
            status[mode]='NO' if status['short']=='NO' else dec[1]
        final[word]=status
        tasks=[k for k,v in status.items() if v=='UNKNOWN']
        if tasks:jobs.append((word,tasks))
    with ProcessPoolExecutor(max_workers=12) as pool:out=dict(pool.map(resolve,jobs))
    for w,row in out.items():
        for k,r in row.items():final[w][k]=r['status']
        if final[w]['short']=='NO':
            assert not any(v=='YES' for v in final[w].values())
            final[w].update(actual='NO',displaced='NO')
    cross_jobs=[(w,['plusE5','actual']) for w,v in final.items() if v['short']=='YES']
    with ProcessPoolExecutor(max_workers=12) as pool:cross=dict(pool.map(resolve,cross_jobs))
    assert all(v['actual']['status']==final[w]['actual'] for w,v in cross.items())
    print('plus E5',Counter(v['plusE5']['status'] for v in cross.values()))
    counts={k:dict(Counter(v[k] for v in final.values())) for k in ('short','actual','displaced')}
    print('reconditioned',len(out),counts)
    paths=[BRANCH,Path(__file__),HERE/'stutter_card18_joint.py',HERE/'stutter_word_census.py',CORPUS]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(counts=counts,refits=out,cross=cross,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})))

