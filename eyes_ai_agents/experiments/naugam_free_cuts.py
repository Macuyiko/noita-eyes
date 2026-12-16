"""Couple private single-panel histories through one cyclic order, with 66 at zero."""
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
from pathlib import Path
from pysat.formula import IDPool
from pysat.card import CardEnc,EncType
from pysat.solvers import Solver
from naugam_full_domains import ALL,ROOT,rot,propagate
from naugam_panel_cuts import prune


def panel(job):
    name,row=job
    vp,_=propagate({name:row},37,40,2)
    if vp is None:return []
    base=vp[name]
    result=[]
    for h in range(83):
        if not base[0][66]>>h&1:continue
        child=[[s.copy() for s in base]]
        child[0][0][66]=1<<h
        if not prune([row],child,[],0):continue
        result.append((h,[rot(x,-h) for x in child[0][0]]))
    return result


def sat_screen(marginals):
    pool=IDPool();clauses=[]
    def one(lits):
        clauses.append(lits)
        if len(lits)>1:
            clauses.extend(CardEnc.atmost(lits,1,vpool=pool,encoding=EncType.seqcounter).clauses)
    slots=[[pool.id(('s',c,j)) for j in range(83)] for c in range(83)]
    for row in slots:one(row)
    for col in zip(*slots):one(list(col))
    for p,options in enumerate(marginals):
        choices=[]
        for h,masks in options:
            selected=pool.id(('p',p,h));choices.append(selected)
            for c,m in enumerate(masks):
                if m==ALL:continue
                if m.bit_count()<42:
                    clauses.append([-selected]+[x for j,x in enumerate(slots[c]) if m>>j&1])
                else:
                    clauses.extend([[-selected,-x] for j,x in enumerate(slots[c]) if not m>>j&1])
        one(choices)
    with Solver(name='cadical195',bootstrap_with=clauses) as s:
        s.conf_budget(100000)
        status=s.solve_limited()
        if status is not True:return dict(status='excluded' if status is False else 'capped')
        model=set(s.get_model())
        cuts=[next(h for h,_ in opts if pool.id(('p',p,h)) in model) for p,opts in enumerate(marginals)]
        root=[next(j for j,x in enumerate(ss) if x in model) for ss in slots]
        assert sorted(root)==list(range(83))
        for cut,opts in zip(cuts,marginals):
            assert all(mask>>j&1 for mask,j in zip(dict(opts)[cut],root))
        return dict(status='marginal fit',cuts=cuts,positions=root)


def run():
    src=ROOT/'data/corpus.json'
    d=json.loads(src.read_bytes())['full']
    assert sum(map(len,d.values()))==1036
    cases=[]
    with ProcessPoolExecutor(max_workers=9) as pool:
        for start in (0,1):
            marginals=list(pool.map(panel,[(p,r[start:]) for p,r in d.items()]))
            result=sat_screen(marginals)
            if result['status']=='marginal fit':
                depths=[]
                for row,h in zip(d.values(),result['cuts']):
                    deck=[None]*83
                    for c,j in enumerate(result['positions']):deck[(h+j)%83]=c
                    length=0
                    for c in row[start:]:
                        p=deck.index(c)
                        if p>=37:break
                        q=(p+40)%83;deck[p],deck[q]=deck[q],deck[p];deck=deck[-2:]+deck[:-2]
                        length+=1
                    depths.append(length)
                result['replay_lengths']=depths
            cases.append(dict(result=result,cut_domain_sizes=list(map(len,marginals))))
            print(start,cases[-1]['cut_domain_sizes'],result['status'],flush=True)
    return dict(cases=cases,order=list(d),coords='raw0/raw1; private cuts of common order; 66 at canonical slot0',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                        (src,Path(__file__),Path(__file__).with_name('naugam_panel_cuts.py'),Path(__file__).with_name('naugam_full_domains.py'))})


if __name__=='__main__':
    Path(__file__).with_suffix('.json').write_text(json.dumps(run(),indent=2))
