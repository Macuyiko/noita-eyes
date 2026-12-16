from pathlib import Path
import sys,time,json,random,hashlib
Z=Path(__file__)
sys.path.insert(0,str(Z.parent/'faro_mirrors'))
from wheel_single_bad_pair import build,source,prefix_tree
from pysat.solvers import Cadical195
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
sha=lambda b:hashlib.sha256(b).hexdigest()
D=json.loads(source.read_bytes())['full']
def plant(rows,d,seed):
    r=random.Random(seed)
    H={0}
    def risk(H):
        return sum(((d if h==0 else h)-1)%83 in H for h in H)
    for x in r.sample(range(1,83),82):
        if risk(H|{x})<=1:H.add(x)
    root=r.sample(range(83),83)
    tree=prefix_tree(rows);states={0:(root,None)}
    lookup={}
    for v,edges in enumerate(tree):
        b,skip=states[v]
        pool=sorted(H-{skip})
        for (c,w),h in zip(edges.items(),r.sample(pool,len(edges))):
            a=b[:]
            lookup[v,c]=a[h]
            if h==0:a[0],a[d]=a[d],a[0]
            states[w]=(a[1:]+a[:1],((d if h==0 else h)-1)%83)
    R=[]
    for row in rows:
        v=0;R.append([])
        for c in row:
            R[-1].append(lookup[v,c]);v=tree[v][c]
    return R,root,sorted(H)
def trial(job):
    d,start,cap,ctrl=job
    rows=[r[start:]for r in D.values()]
    if ctrl:rows,root,H=plant(rows,d,2200000+d+100*start)
    cnf,card,bad=build(rows,d)
    with Cadical195(bootstrap_with=cnf) as s:
        for i in range(83):s.add_clause([84+i if not i else -84-i])
        s.add_clause([1])
        if ctrl:
            for i,c in enumerate(root):s.add_clause([card(i,c)]);s.add_clause([i+1 if i in H else -i-1])
        s.conf_budget(cap);ans=s.solve_limited()
        res=dict(d=d,start=start,status=str(ans),cap=cap,stats=s.accum_stats(),control=ctrl)
        if ans:
            model=set(s.get_model())
            key=[next(c for c in range(83) if card(i,c) in model) for i in range(83)]
            heads=[i for i in range(83) if i+1 in model]
            assert len(set(key))==83 and 0 in heads
            assert sum(((d if h==0 else h)-1)%83 in heads for h in heads)<=1
            if ctrl:assert key==root and H==heads
            count=0
            for row in rows:
                a=key[:]
                for c in row:
                    h=a.index(c);assert h in heads
                    if h==0:a[0],a[d]=a[d],a[0];count+=1
                    a=a[1:]+a[:1]
            res.update(key=key,heads=heads,events=count,hash=sha(json.dumps([rows,key,heads]).encode()))
        if ctrl:assert ans
    return res
if __name__=='__main__':
    jobs=[(d,start,50000,ctrl) for ctrl in [True,False] for start in range(2) for d in (range(1,83) if not ctrl else [1,2,7,21,41,42,62,76,81,82])]
    files=[Z,source]+[Z.parent/'faro_mirrors'/(x+'.py')for x in ['wheel_single_bad_pair','wheel_shared_scan','wheel_token_cnf','block_tree']]
    rec=[];t=time.monotonic()
    with ProcessPoolExecutor(6) as pool:
        for r in pool.map(trial,jobs):
            rec.append(r)
            if len(rec)%10==0 or len(rec)==len(jobs):
                print(len(rec),Counter((x['control'],x['status']) for x in rec),round(time.monotonic()-t,1),flush=True)
                Z.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in files},coordinates='all nine raw0 or raw1 full to end, one possible double, no input ties',results=rec))+'\n')
