"""Read-window cycle packing with fresh private decks for each ordinary run."""
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import random

from ortools.sat.python import cp_model

ROOT=Path(__file__).resolve().parents[1]


def canonical(n,mask):
    return min(sum(1<<((h+s)%n) for h in range(n) if mask>>h&1) for s in range(n))


def types(limit):
    result=set()
    for n in range(2,limit+1):
        for mask in range(1,1<<n):
            near=((mask<<1)|(mask>>(n-1)))&((1<<n)-1)
            if near&mask:continue
            back=(mask>>1)|((mask&1)<<(n-1))
            if near|back|mask==(1<<n)-1:result.add((n,canonical(n,mask)))
    return sorted(result)


def extract(key):
    perm=key['ordinary']
    special=set(map(int,key['moves']))
    heads=set(key['heads'].values())-special
    seen=set()
    counts=Counter()
    for i in range(len(perm)):
        if i in seen:continue
        cyc=[]
        while i not in seen:
            seen.add(i);cyc.append(i);i=perm[i]
        n=len(cyc)
        mask=sum(1<<k for k,x in enumerate(cyc) if x in heads)
        if mask:counts[n,canonical(n,mask)]+=1
    return counts


def feasible(word,inventory,capacity):
    # For entry label at physical phase p, observed times require heads p-t.
    domains={c:[] for c in set(word)}
    model=cp_model.CpModel()
    ns=[]
    usage={}
    for (n,mask),limit in inventory.items():
        count=model.new_int_var(0,limit,'n') if capacity else limit
        ns.append(n*count)
        for p in range(n):
            key=(n,mask,p)
            usage[key]=[]
            allowed={c for c in domains}
            for t,c in enumerate(word):
                if not(mask>>((p-t)%n)&1):allowed.discard(c)
            for c in allowed:domains[c].append(key)
    if capacity:model.add(sum(ns)<=capacity)
    counts={}
    for key in inventory:
        counts[key]=ns[list(inventory).index(key)]
    for domain,multiplicity in Counter(map(tuple,domains.values())).items():
        if not domain:return False
        alloc=[]
        for key in domain:
            x=model.new_int_var(0,multiplicity,'x')
            alloc.append(x);usage[key].append(x)
        model.add(sum(alloc)==multiplicity)
    for (n,mask,p),vs in usage.items():
        if vs:model.add(n*sum(vs)<=counts[n,mask])
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=8
    solver.parameters.max_time_in_seconds=15
    st=solver.solve(model)
    if st==cp_model.INFEASIBLE:return False
    assert st in (cp_model.OPTIMAL,cp_model.FEASIBLE),solver.status_name(st)
    return True


def cover(row,inventory,capacity):
    start=1
    cuts=[]
    while start<len(row):
        lo=start;hi=len(row)+1
        while hi-lo>1:
            mid=(hi+lo)//2
            if feasible(row[start:mid],inventory,capacity):lo=mid
            else:hi=mid
        if lo==len(row):break
        cuts.append(lo);start=lo+1
    return cuts


def main():
    source=ROOT/'data/corpus.json'
    fits=Path(__file__).with_name('four_copy_short_cycles.json')
    rows=json.loads(source.read_text())['full']
    models={'free':({x:83//x[0] for x in types(7)},83)}
    for k,item in json.loads(fits.read_text())['cases'].items():
        models[k]=(extract(item['fit']['key']),None)
    rng=random.Random(1915)
    orders=[]
    controls=[]
    for _ in range(3):
        order=rng.sample(range(6),6);orders.append(order)
        controls.append({p:w[:1]+sum((w[1+16*i:17+16*i] for i in order),[])+w[97:] for p,w in rows.items()})
    results={}
    for name,(inventory,capacity) in models.items():
        target={p:cover(w,inventory,capacity) for p,w in rows.items()}
        null=[sum(len(cover(w,inventory,capacity)) for w in ctrl.values()) for ctrl in controls]
        results[name]=dict(cuts=target,total=sum(map(len,target.values())),controls=null,inventory=str(inventory))
        print(name,results[name]['total'],null,flush=True)
    plants=[]
    for k in ('4','5','6'):
        key=json.loads(fits.read_text())['cases'][k]['fit']['key']
        ordinary=key['ordinary'];moves={int(g):v for g,v in key['moves'].items()}
        heads=sorted(set(key['heads'].values())-moves.keys())
        deck=rng.sample(range(83),83);root=deck[:];out=[-1];ex=[]
        for t in range(1,138):
            h=rng.choice(heads)
            if t%31==0:h=rng.choice(sorted(moves));ex.append(t)
            out.append(deck[h]);deck=[deck[j] for j in moves.get(h,ordinary)]
        for model in ('free',k):
            inv,cap=models[model]
            assert len(cover(out,inv,cap))<=len(ex)
            assert all(feasible(out[a+1:b],inv,cap) for a,b in zip([0]+ex,ex+[len(out)]))
        plants.append(hashlib.sha256(bytes(root+ordinary+sum(moves.values(),[]))).hexdigest())
    path=Path(__file__)
    path.with_suffix('.json').write_text(json.dumps(dict(results=results,orders=orders,plant_keys=plants,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,fits,path)},coordinates='Raw[1,end), nine bodies; each cut raw index consumes one exceptional cell, ordinary intervals free independent starting charts. Free inventory may vary by interval.',seed=1915)))
if __name__=='__main__':main()
