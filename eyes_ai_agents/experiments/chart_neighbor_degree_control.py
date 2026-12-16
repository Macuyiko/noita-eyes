"""Diagnostic conditional on the simple neighbor graph degrees after seeing H1 score."""
import hashlib
import json
import random
from pathlib import Path
import numpy as np
from chart_neighbor_distances import CORES,ROOT,N,distances
from collections import Counter


def auc(d, anchors, tests):
    a,b=np.array(anchors).T
    x,y=np.array(tests).T
    z=((d[x[:,None],a][:,None,:]-d[y[:,None],b][None,:,:])**2).sum(axis=2)
    truth=z.diagonal()[:,None]
    return float(((z>truth).sum()+0.5*((z==truth).sum()-len(x)))/(len(x)*(len(x)-1)))


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_text())["full"]
    rng=random.Random(191102)
    out=[]
    for p,i,q,j,n,omit in CORES:
        count=Counter(zip(rows[p][i:i+n],rows[q][j:j+n]))
        anchors=[k for k,v in count.items() if v>1]
        tests=[k for k,v in count.items() if v==1]
        bg=[v[1:] for name,v in rows.items() if name not in omit]
        d=distances(bg)
        edges=[tuple(map(int,z)) for z in zip(*np.where(np.triu(d==1,1)))]
        scores=[]
        for _ in range(199):
            es=edges.copy()
            seen=set(es)
            for _ in range(len(es)*10):
                h,k=rng.sample(range(len(es)),2)
                a,b=es[h];c,e=es[k]
                if rng.randrange(2):c,e=e,c
                u,v=tuple(sorted((a,c))),tuple(sorted((b,e)))
                if len({a,b,c,e})<4 or u in seen or v in seen:continue
                seen.difference_update((es[h],es[k]))
                es[h],es[k]=u,v
                seen.update((u,v))
            assert Counter(x for edge in es for x in edge)==Counter(x for edge in edges for x in edge)
            scores.append(auc(distances(es),anchors,tests))
        val=auc(d,anchors,tests)
        out.append(dict(auc=val,degree_null_ge=sum(x>=val for x in scores),scores=scores,edge_count=len(edges)))
    print([(x["auc"],x["degree_null_ge"]) for x in out])
    path=Path(__file__)
    path.with_suffix(".json").write_text(json.dumps(dict(results=out,seed=191102,coordinates=CORES,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,path,path.with_name("chart_neighbor_distances.py"))})))
if __name__=="__main__":main()
