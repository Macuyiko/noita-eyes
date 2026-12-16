"""Extract small two-eye certificates and audit them with direct Boolean matrices."""
from triple_rule_pair import fn,geo,rows,here,src,np,Path,hashlib,json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
source=here/'triple_rule_pair.json'
def audit(g):
    mid,a,b,c,d,q=g
    allowed=np.array([int(geo['masks'][mid][2])>>i&1 for i in range(83)],np.uint8)
    allrows=list(rows.values());text=np.array(sum(allrows,[]),np.int32);ls=np.array(list(map(len,allrows)),np.int32)
    def native(y):
        out=np.empty((83,83),np.uint8)
        fn(text,ls,len(ls),allowed,q,a,b,c,d,60,y,out);return out
    tables={y:native(y) for y in range(83) if y!=60}
    left=set(range(83));selected=[]
    while left:
        y=min(tables,key=lambda y:sum(tables[y][i].any() for i in left))
        reduced={i for i in left if tables[y][i].any()}
        if reduced==left:break
        selected.append(y);left=reduced
    swap=np.arange(83)
    swap[a],swap[b]=b,a;swap[c],swap[d]=d,c
    ordinary=np.arange(83)!=q;head=allowed.astype(bool)
    nmap=(np.arange(83)+1)%83;bmap=(swap+1)%83
    # Both distinct marked slots are actually advanced under each allowed row.
    for y in selected:
        common=np.ones((83,83),bool)
        for row in allrows:
            future=~np.eye(83,dtype=bool)
            for value in reversed(row):
                norm=future[np.ix_(nmap,nmap)]
                special=future[np.ix_(bmap,bmap)]
                if value==60:future=np.where(ordinary[:,None],norm,special)&head[:,None]
                elif value==y:future=np.where(ordinary[None,:],norm,special)&head[None,:]
                else:future=norm|(special&ordinary[:,None]&ordinary[None,:])
            common&=future
        assert np.array_equal(common,tables[y].astype(bool))
    return dict(geometry=g,partners=selected,remaining=sorted(left))
if __name__=='__main__':
    gs=[r['geometry'] for r in json.loads(source.read_bytes())['results']]
    with ThreadPoolExecutor(max_workers=4) as pool:res=list(pool.map(audit,gs))
    print(Counter((len(r['partners']),len(r['remaining'])) for r in res))
    (here/'triple_rule_pair_audit.json').write_text(json.dumps(dict(results=res,coords='raw0, all panels; independent pair trajectory recurrence',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,source,Path(__file__))})))
