"""Pack disconnected head constraints into existing finite orbits; verify the four-read square."""
import hashlib
import itertools
import json
from pathlib import Path
from overlap_free_flanks import central,extend,SPANS,solve,pieces,reduce,replay

HERE=Path(__file__).resolve().parent


def pack(args):
    status,minparts=solve(args)
    allparts=pieces(args)
    bins=[]
    for i in sorted(range(len(allparts)),key=lambda i:-minparts[i][1][0]):
        pos,rel,neq=allparts[i]
        for nodes,lat in bins:
            if any(reduce(v,lat) for v in rel) or any(not reduce(v,lat) for v in neq):continue
            occupied={u:reduce(v,lat) for u,v in nodes.items()}
            for x,y in itertools.product(range(lat[1]),range(lat[3])):
                shifted={u:(a+x,b+y) for u,(a,b) in pos.items()}
                valid=True
                for u,v in shifted.items():
                    r=reduce(v,lat)
                    for w,k in occupied.items():
                        if r==k and ((u[0]=='c' and u[:2]==w[:2]) or {u[0],w[0]}=={'h','r'} or (u[0]==w[0]=='h' and 46 in (u[1],w[1]))):
                            valid=False;break
                    if not valid:break
                if valid:
                    nodes.update(shifted);break
            else:continue
            break
        else:bins.append((pos.copy(),minparts[i][1]))
    assert sum(lat[0] for _,lat in bins)<=83
    return replay(args,bins)


if __name__=='__main__':
    source=HERE.parent/'data/corpus.json';data=json.loads(source.read_bytes())['full']
    rows=[data[n][a:b] for n,a,b in SPANS]
    prior=HERE/'overlap_free_flanks.json'
    audit=json.loads(prior.read_bytes())
    unresolved=[(r,k) for r in audit['results'] for k,s in r['outcomes'].items() if s=='unresolved']
    assert len(unresolved)==1
    r,k=unresolved[0]
    key=pack(extend(central(rows,r['later'],r['chosen']),audit['extra'],[int(b) for b in k]))
    f=[(i,data['W4'][59+i],data['E5'][58+i]) for i in (1,2)]
    g=[(i,data['W4'][60+i],data['E5'][58+i]) for i in (8,24)]
    F={x:y for _,x,y in f};G={x:y for _,x,y in g}
    assert G[F[54]]==F[57] and G[54]==20 and 20!=57
    print('merged orbit total',sum(key['orbitSizes']),'square',f,g)
    files=(source,prior,Path(__file__),HERE/'overlap_shared_entry_orbits.json')
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(key=key,case=[r['later'],r['chosen'],k],pre=f,post=g,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
