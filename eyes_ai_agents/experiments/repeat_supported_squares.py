import itertools,json
from collections import Counter,defaultdict
from pathlib import Path
base=Path(__file__).parent
src=base.parent/"data/corpus.json";prior=base/"private_trigger_nine.json"
rows=json.loads(src.read_bytes())["full"]
assert sum(map(len,rows.values()))==1036
wins=json.loads(prior.read_bytes())["windows"][:7]
def edge(i,k):
    p,t,q,s,n=wins[i]
    return tuple(sorted(((p,t+k),(q,s+k))))
def closure(edges):
    par={}
    def f(x):
        while x in par:x=par[x]
        return x
    for a,b in edges:
        x=f(a);y=f(b)
        if x!=y:par[x]=y
    return f
def scan(rows):
    weak=set();tables=[]
    for i,(p,t,q,s,n) in enumerate(wins):
        a,b=rows[p][t:t+n],rows[q][s:s+n]
        assert all((u==v)==(x==y) for (u,x),(v,y) in itertools.combinations(zip(a,b),2))
        weak.update(edge(i,k) for k,v in enumerate(a) if a.count(v)>1)
        pair=list(zip(a,b))
        for rev in (0,1):
            tab=defaultdict(list)
            for k,xy in enumerate(pair):tab[xy[rev]].append((k,xy[1-rev]))
            tables.append((i,rev,tab))
    f=closure(weak);out=[]
    for (i,ri,F),(j,rj,G) in itertools.combinations(tables,2):
        if i==j:continue
        for x in F.keys() & G.keys():
            for (ix,y),(jx,z) in itertools.product(F[x],G[x]):
                for (iy,v),(jz,u) in itertools.product(F.get(z,[]),G.get(y,[])):
                    if u==v:continue
                    spans=[(i,min(ix,iy),max(ix,iy)+1),(j,min(jx,jz),max(jx,jz)+1)]
                    links={edge(k,l) for k,a,b in spans for l in range(a,b)}
                    needed={(a,b) for a,b in links if f(a)!=f(b)}
                    extra=set()
                    # Minimum added ties to connect every required pair after weak closure.
                    forest=closure(weak)
                    for e in sorted(needed):
                        if forest(e[0])!=forest(e[1]):
                            extra.add(e);forest=closure(weak|extra)
                    out.append(dict(spans=spans,dirs=[ri,rj],paths=[[x,y,u],[x,z,v]],need=len(extra),extra=sorted(extra),width=sum(b-a for k,a,b in spans)))
    return sorted(out,key=lambda r:(r["need"],r["width"],r["spans"]))
if __name__=="__main__":
    r=scan(rows)
    import hashlib,random
    rng=random.Random(1697);controls=[]
    all_ties=[edge(i,j) for i,(*_,n) in enumerate(wins) for j in range(n)]
    component=closure(all_ties)
    for _ in range(12):
        deck=rng.sample(range(83),83);cuts=[rng.randrange(83) for _ in range(37)]
        pt={};ct={}
        for p,row in rows.items():
            phase=rng.randrange(83);out=[]
            for t in range(len(row)):
                h=pt.setdefault(component((p,t)),rng.randrange(37))
                out.append(deck[(phase+h)%83]);phase=(phase+cuts[h])%83
            ct[p]=out
        assert scan(ct)==[]
        controls.append(hashlib.sha256(repr((deck,cuts,ct)).encode()).hexdigest())
    print("squares",len(r),"minimum extra",r[0]["need"])
    base.joinpath("repeat_supported_squares.json").write_text(json.dumps(dict(records=r,control_hashes=controls,scope="Seven exposed nonliteral windows, both orientations. Contiguous ranges only, records are enumerations and can duplicate one square.",hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in (Path(__file__),src,prior)})))
