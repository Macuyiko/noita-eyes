from pathlib import Path
import json,sys,hashlib,math
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sys.path.insert(0,str(ROOT))
from eyes import load_corpus
def frobenius(q,r,aux=0):
    # Nonzero elements are powers of a primitive element. q-1 indexes zero, q infinity.
    return [(a*r)%(q-1) for a in range(q-1)]+list(range(q-1,q+1+aux))
def orbits(f):
    seen=set();out=[]
    for a in range(len(f)):
        if a in seen:continue
        orb=[];v=a
        while v not in seen:seen.add(v);orb.append(v);v=f[v]
        assert v==a;out.append(orb)
    return out
def embed(pairs,f,closed):
    edges=dict(pairs);inv={b:a for a,b in pairs}
    assert len(edges)==len(inv)
    fixed=sorted({a for a,b in pairs if a==b})
    groups=orbits(f);single=[o for o in groups if len(o)==1];other=[o for o in groups if len(o)>1]
    chart={}
    for x in fixed:chart[x]=single.pop()[0]
    active={y for e in pairs for y in e}
    for x in sorted(active-inv.keys()):
        run=[x]
        while run[-1] in edges:run.append(edges[run[-1]])
        o=next(o for o in other if len(o)>=len(run));other.remove(o)
        chart.update(zip(run,o))
    available=set(range(len(f)))-set(chart.values())
    if closed:
        required=set(chart.values())
        for orb in groups:
            if required.intersection(orb):required.update(orb)
        # Add whole orbits to reach exactly 83.
        sizes={len(required):set(required)}
        for orb in groups:
            if required.intersection(orb):continue
            for n,s in list(sizes.items()):
                if n+len(orb)<=83:sizes.setdefault(n+len(orb),s|set(orb))
        available=sizes[83]-set(chart.values())
    for x,v in zip(sorted(set(range(83))-chart.keys()),sorted(available)):chart[x]=v
    values=[chart[x] for x in range(83)]
    assert len(set(values))==83 and all(f[chart[a]]==chart[b] for a,b in pairs)
    if closed:assert set(map(f.__getitem__,values))==set(values)
    return values
def candidates():
    for p in range(2,1332):
        if any(p%d==0 for d in range(2,math.isqrt(p)+1)):continue
        q=p;m=1
        while q<=1331:
            if q+1>=83:
                for e in range(1,m):
                    g=math.gcd(m,e);r=p**g;d=m//g
                    if r+1>=10 and d>=3:yield q,p,e,r,d
            q*=p;m+=1
def run():
    c=load_corpus();rows=list(zip(c['E1'][33:50],c['W1'][33:50]))
    fixed={x for x,y in rows if x==y}
    assert len(fixed)==10 and dict(rows)[51]==26 and dict(rows)[26]==20
    survivors=sorted(candidates());assert {v[0] for v in survivors}=={729,1331}
    out=dict(raw=rows,field_candidates=survivors,witnesses={})
    for name,q,r,closed,aux,drop in [('open',729,9,False,0,None),('closed',1331,11,True,0,None),('compact_34',81,9,True,1,34),('compact_36',81,9,True,1,36)]:
        f=frobenius(q,r,aux);used=[v for i,v in enumerate(rows,33) if i!=drop]
        chart=embed(used,f,closed)
        errors=[i for i,(a,b) in enumerate(rows,33) if f[chart[a]]!=chart[b]]
        assert errors==([] if drop is None else [drop])
        out['witnesses'][name]=dict(q=q,power=r,aux=aux,chart=chart,errors=errors,closed=closed)
    out['coordinates']='zero-based header-inclusive half-open';out['sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'data/corpus.json',Path(__file__)]}
    for v in out['witnesses'].values():v['chart_sha256']=hashlib.sha256(json.dumps(v['chart'],separators=(',',':')).encode()).hexdigest()
    (HERE/'result.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':run()

