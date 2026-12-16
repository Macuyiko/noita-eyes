"""Enumerate maximal head sets on independent cycles. Pack surviving layouts across sides."""
from pathlib import Path
import hashlib
import json
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
from ortools.sat.python import cp_model

ROOT=Path(__file__).resolve().parents[1]


def layouts(m):
    # Gaps 2 or 3 characterize maximal independent sets on a cycle (m>=2).
    found=set()
    def visit(pos,mask):
        if pos==m:
            bits=mask
            for _ in range(m):
                bits=(bits>>1)|((bits&1)<<(m-1))
                if bits<mask:return
            found.add(mask)
            return
        for gap in (2,3):
            if pos+gap<=m:visit(pos+gap,mask|(1<<pos))
    # Representatives must start at a head; compare only rotations with bit zero set.
    # A minimum numerical rotation always has low bit 1 for a nonempty proper necklace.
    visit(0,0)
    return sorted(found)


def maximal_brute(m):
    limit=(1<<m)-1
    def ro(x,r):return ((x<<r)|(x>>(m-r)))&limit
    return {min(ro(x,r) for r in range(m)) for x in range(1,limit+1)
            if not x&ro(x,1) and x|ro(x,1)|ro(x,m-1)==limit}


def feasible(m,sides,n):
    masks=layouts(m)
    periods=[]
    for side in sides:
        bits=[0]*n
        for row in side:
            for t,c in enumerate(row):bits[c]|=1<<(t%m)
        periods.append(np.array(bits,dtype=np.uint64))
    good={}
    for begin in range(0,len(masks),256):
        block=np.array(masks[begin:begin+256],dtype=np.uint64)
        rot=np.stack([((block>>r)|(block<<(m-r)))&((1<<m)-1) for r in range(m)],axis=1)
        idx=np.arange(len(block))
        for times in periods:
            if not len(idx):break
            ok=(rot[idx,:,None]&times)==times
            idx=idx[ok.any(axis=1).sum(axis=1)>=m]
        for j in idx:
            choices=[]
            for times in periods:
                ok=(rot[j,:,None]&times)==times
                match=maximum_bipartite_matching(csr_matrix(ok),perm_type='column')
                if (match<0).any():break
                choices.append([np.flatnonzero(row).tolist() for row in ok])
            if len(choices)==len(sides):good[masks[begin+j]]=choices
    return len(masks),good


def pack(allgood,n,limit):
    model=cp_model.CpModel()
    taken=[[[] for _ in range(n)] for _ in range(2)]
    terms=[]
    records=[]
    for m,good in allgood.items():
        for mask,sides in good.items():
            mult=model.new_int_var(0,limit//m,'copies')
            terms.append(m*mult)
            indexed=[[],[]]
            records.append((m,mask,mult,indexed))
            for s,side in enumerate(sides):
                for slot in side:
                    vals=[]
                    for c in slot:
                        x=model.new_bool_var('chosen')
                        vals.append(x)
                        taken[s][c].append(x)
                    indexed[s].append(list(zip(slot,vals)))
                    model.add(sum(vals)==mult)
    for side in taken:
        for vs in side:model.add_at_most_one(vs)
    model.add(sum(terms)<=limit)
    model.maximize(sum(terms))
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=8
    assert solver.solve(model)==cp_model.OPTIMAL
    witness=[]
    for m,mask,mult,indexed in records:
        byside=[[[c for c,x in slot if solver.value(x)] for slot in side] for side in indexed]
        for k in range(solver.value(mult)):
            witness.append(dict(m=m,mask=mask,labels=[[slot[k] for slot in side] for side in byside]))
    assert sum(c['m'] for c in witness)==int(solver.objective_value)
    return witness


def audit(witness,sides):
    for s,side in enumerate(sides):
        seen=set()
        for cycle in witness:
            labels=cycle['labels'][s]
            m,mask=cycle['m'],cycle['mask']
            assert len(set(labels))==m and seen.isdisjoint(labels)
            seen.update(labels)
            for row in side:
                for t,c in enumerate(row):
                    if c in labels:
                        assert mask&(1<<((labels.index(c)+t)%m))


if __name__=='__main__':
    for m in range(2,15):assert set(layouts(m))==maximal_brute(m)
    small=[[[0,1,0,1],[2,3,2,3]],[[1,0,1,0],[2,3,2,3]]]
    planted=pack({2:feasible(2,small,4)[1]},4,4)
    audit(planted,small)
    assert sum(c['m'] for c in planted)==4
    corpus=ROOT/'data/corpus.json'
    old=Path(__file__).with_name('side_inert_cycles.json')
    bounds=json.loads(old.read_bytes())['bounds']
    rows=json.loads(corpus.read_bytes())['full']
    result={}
    for start in (0,1):
        sides=[[r[start:] for name,r in rows.items() if name.startswith(side)] for side in 'EW']
        good={}
        counts={}
        for m in range(2,84):
            if bounds[str(start)][str(m)]['free']<m:continue
            cnt,good[m]=feasible(m,sides,83)
            counts[m]=[cnt,list(good[m])]
        witness=pack(good,83,81)
        audit(witness,sides)
        total=sum(c['m'] for c in witness)
        forced=[sorted(set(range(83))-{c for layouts_ in good.values() for opts in layouts_.values() for slot in opts[s] for c in slot}) for s in range(2)]
        print('forced East/West',list(map(len,forced)))
        result[start]=dict(layouts=counts,maxUntouched=total,packing=witness,forcedLongCycle=forced)
        print(start,total,[(m,len(g)) for m,g in good.items() if g],flush=True)
    result['hashes']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (Path(__file__),old,corpus)}
    Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=2))
