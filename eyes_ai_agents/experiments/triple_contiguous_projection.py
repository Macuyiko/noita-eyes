"""Project the frozen class schedule onto contiguous read heads at every cut stride."""
from functools import lru_cache
from collections import Counter
from pathlib import Path
import hashlib,json
from triple_binary_cut import components,constraints,here,src,rows
catalog=here/'triple_binary_cut.json'
def head_shapes(item,single=True):
    h,j,m=item
    hs={0:{int(a):b for a,b in h.items()},2:{int(a):b for a,b in j.items()}}
    edges=constraints(hs)+[((0,a),(2,b),10-41) for a,b in m]
    if single:edges.append(((0,rows['E4'][67]),(2,rows['E5'][99]),10-41))
    reads=[]
    for p,row in enumerate([rows['E4'][57:102],rows['W4'][59:105],rows['E5'][58:103]]):
        event={0:10,1:-1,2:41}[p]
        for t,c in enumerate(row):
            label=hs[p].get(c,c) if p in hs and t>event else c
            node=(p,label)
            edges.append((node,node,0))
            reads.append((node,t,t==event))
    parts=components(edges)
    if parts is None:return None
    dirs={v:(i,z) for i,g in enumerate(parts) for v,z in g.items()}
    ordinary=[set() for _ in parts];rare=[set() for _ in parts]
    for node,t,b in reads:
        i,z=dirs[node]
        (rare if b else ordinary)[i].add((z+t)%83)
    if any(x&y for x,y in zip(ordinary,rare)):return None
    return hs,parts,dirs,reads,ordinary,rare

@lru_cache(None)
def strides(shape):
    keep=(1<<42)-2
    for s in range(1,42):
        v=sorted(x*s%83 for x in shape)
        if len(v)<2:continue
        size=84-max((b-a)%83 for a,b in zip(v,v[1:]+v[:1]))
        if size>s:keep ^=1<<s
    return keep
def main():
    items=json.loads(catalog.read_bytes())['placements']
    hits=[];valid=0;counts=Counter()
    for idx,it in enumerate(items):
        g=head_shapes(it)
        if g is None:continue
        valid+=1
        mask=(1<<42)-2
        for shape in sorted(g[-2],key=len,reverse=True):
            if len(shape)>1:
                low=min(shape)
                mask&=strides(tuple(sorted(x-low for x in shape)))
            if not mask:break
        if mask:
            s=[i for i in range(1,42) if mask>>i&1]
            hits.append((idx,s));counts.update(s)
    print('valid',valid,'passing',len(hits),counts,flush=True)
    (here/'triple_contiguous_projection.json').write_text(json.dumps(dict(placements=hits,viable=valid,counts=counts,coords='N1449 raw0 same class schedule, one trigger, independent deck entries, all contiguous universally no-double alphabets, strides up to reflection',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (catalog,src,Path(__file__),here/'triple_binary_cut.py')})))
if __name__=='__main__':main()
