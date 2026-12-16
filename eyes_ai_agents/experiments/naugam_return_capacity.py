"""Same-head returns consume competing unit-capacity passive swaps."""
import hashlib
import itertools
import json
from pathlib import Path
import random

from ortools.sat.python import cp_model

ROOT=Path(__file__).resolve().parents[1]


def jobs(row,rate,n,allowed=None):
    seen={}
    zero=[]
    positive=[]
    for j,c in enumerate(row):
        if c in seen:
            i=seen[c]
            g=j-i
            cost=(1+rate*g)%n
            if cost<g and (allowed is None or g in allowed):
                if cost:positive.append((i+1,j,cost))
                else:zero.append((i,j))
        seen[c]=j
    return zero,positive


def pack(items):
    if not items:return 0,[]
    model=cp_model.CpModel()
    select=[model.new_bool_var('keep') for j in items]
    left=sorted({a for a,b,w in items})
    right=sorted({b for a,b,w in items})
    for a in left:
        for b in right:
            if b<=a:continue
            contained=[(x,w) for x,(l,r,w) in zip(select,items) if a<=l and r<=b]
            if sum(w for x,w in contained)>b-a:
                model.add(sum(w*x for x,w in contained)<=b-a)
    model.maximize(sum(select))
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=4
    assert solver.solve(model)==cp_model.OPTIMAL
    chosen=[i for i,x in enumerate(select) if solver.value(x)]
    assert schedule([items[i] for i in chosen])
    return len(chosen),chosen


def schedule(items):
    # Independent earliest-deadline unit-slot allocation.
    work=list(items)
    for t in range(max((b for a,b,w in items),default=0)):
        if any(b<=t and w for a,b,w in work):return False
        active=[(b,i) for i,(a,b,w) in enumerate(work) if a<=t<b and w]
        if active:
            _,i=min(active)
            a,b,w=work[i]
            work[i]=(a,b,w-1)
    return all(not w for a,b,w in work)


def joint_conflicts(rows):
    results=[]
    for name,row in rows.items():
        seen={}
        gaps=[]
        for j,c in enumerate(row):
            if c in seen:gaps.append((seen[c],j,c))
            seen[c]=j
        for (i,j,a),(k,h,b) in itertools.combinations(gaps,2):
            if a==b or max(i,k)+1>=min(j,h):continue
            capacity=max(j,h)-min(i,k)-1
            rates=[]
            for r in range(1,83):
                first=(1+(j-i)*r)%83
                second=(1+(h-k)*r)%83
                if first<j-i and second<h-k:rates.append((r,first,second))
            if rates and all(x+y>capacity for r,x,y in rates):
                for _,x,y in rates:
                    assert not schedule([(i+1,j,x),(k+1,h,y)])
                results.append(dict(panel=name,visits=[[i,j,a],[k,h,b]],capacity=capacity,rates=rates))
    return results


def controls():
    rng=random.Random(1493)
    for _ in range(60):
        items=[]
        for i in range(7):
            a=rng.randrange(6);b=rng.randrange(a+1,9)
            items.append((a,b,rng.randrange(1,b-a+1)))
        oracle=max(len(s) for j in range(8) for s in itertools.combinations(items,j) if schedule(s))
        assert pack(items)[0]==oracle
    checks=[]
    for n,d,s in [(7,1,2),(11,3,7),(83,26,13),(83,8,31)]:
        root=rng.sample(range(n),n);deck=root.copy()
        pt=rng.choices(range(n),k=140);seen={};ct=[];equal=0
        for t,h in enumerate(pt):
            c=deck[h];ct.append(c)
            equal+=c in seen and pt[seen[c]]==h
            seen[c]=t
            j=(h+d)%n;deck[h],deck[j]=deck[j],deck[h]
            deck=deck[-s:]+deck[:-s]
        z,items=jobs(ct,s*pow(d,-1,n)%n,n)
        ceiling=len(z)+pack(items)[0]
        assert equal<=ceiling
        checks.append(dict(n=n,d=d,s=s,equal=equal,bound=ceiling,rootHash=hashlib.sha256(bytes(root)).hexdigest()))
    return checks


def main():
    checks=controls()
    corpus=ROOT/'data/corpus.json'
    rows=json.loads(corpus.read_bytes())['full']
    prior=Path(__file__).with_name('naugam_plain_return_bounds.json')
    earlier=json.loads(prior.read_bytes())['bounds']
    cache={}
    def solve(rate,allowed=None):
        out={}
        for name,row in rows.items():
            zero,items=jobs(row,rate,83,allowed)
            key=tuple(items)
            if key not in cache:cache[key]=pack(items)[0]
            out[name]=len(zero)+cache[key]
        return out
    general={r:solve(r) for r in range(1,83)}
    bounds=[]
    for case in earlier:
        d,s=case['d'],case['s']
        rate=s*pow(d,-1,83)%83
        individual=case['upper']
        out=solve(rate,set(case['gaps']))
        bounds.append(dict(d=d,s=s,upper=min(sum(out.values()),individual),panel=out))
    print('general',sorted([(sum(v.values()),r) for r,v in general.items()],reverse=True)[:6])
    print('width37',sorted([(r['upper'],r['d'],r['s']) for r in bounds],reverse=True)[:6])
    conflicts=joint_conflicts(rows)
    print(conflicts)
    out=dict(twoReturnConflicts=conflicts,rates=general,width37=bounds,controls=checks,coords='raw0 all nine, each interior [i+1,j) eligible for one passive hit per time',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (corpus,prior,Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))

if __name__=='__main__':main()
