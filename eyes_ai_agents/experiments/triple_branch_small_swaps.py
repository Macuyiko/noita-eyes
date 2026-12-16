"""Simultaneously enforce two even relative permutations of transposition distance <=2."""
from triple_branch_support import groups,inspect,here,src,gapfile,winner
import itertools,json,hashlib
from collections import defaultdict,Counter
from pathlib import Path
def candidates(e):
    required=set(e['must_move'])
    for size in (0,3,4):
        if size<len(required):continue
        for extra in itertools.combinations(set(range(83))-required,size-len(required)):
            labels=tuple(sorted(required|set(extra)))
            for perm in itertools.permutations(labels):
                if any(a==b for a,b in zip(labels,perm)):continue
                h=dict(zip(labels,perm))
                if size==4 and any(h[h[a]]!=a for a in labels):continue
                if all(h.get(a,a)==b for a,b in e['arrows']):yield h
def collapse(gs,hs):
    # Both East charts are now expressed in pre-edit ciphertext coordinates.
    parent={}
    def root(x):
        parent.setdefault(x,x)
        while x!=parent[x]:
            parent[x]=parent[parent[x]]
            x=parent[x]
        return x
    for (p,ep,c),v in gs.items():
        if p in hs:
            inv=hs[p]
            parent[root(v)]=root(('pre',p,inv.get(c,c) if ep else c))
    allnodes=gs.copy()
    for x in list(parent):
        if x[0]=='pre':allnodes[x[1],0,x[2]]=x
    mapped={x:root(v) for x,v in allnodes.items()}
    seen=set()
    for (p,ep,c),v in mapped.items():
        if (p,ep,v) in seen:return
        seen.add((p,ep,v))
    return mapped
def main():
    accepted=[]
    for sol in winner['solutions']:
        gs=groups(sol)
        options=[]
        for p in (0,2):
            opts=[]
            for h in candidates(inspect(gs,p)):
                inv={b:a for a,b in h.items()}
                if collapse(gs,{p:inv}) is not None:opts.append(inv)
            options.append(opts)
        for a,b in itertools.product(*options):
            mapped=collapse(gs,{0:a,2:b})
            if mapped is not None:
                accepted.append(dict(sol=sol,inverse_east=[a,b],west=inspect(mapped,1)))
    print(len(accepted),len({str(x['sol']) for x in accepted}), Counter(len(r['west']['must_move']) for r in accepted))
    print(sorted({tuple((t+57 if p==0 else t+58,p) for t,p in r['sol']) for r in accepted})[:30])
    (here/'triple_branch_small_swaps.json').write_text(json.dumps(dict(accepted=accepted,coords='N1443 raw0; sol relative E4 57, tracks E4 W4 E5; compatibility of partial charts only',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,gapfile,here/'triple_branch_support.py',Path(__file__))})))
if __name__=='__main__':main()
