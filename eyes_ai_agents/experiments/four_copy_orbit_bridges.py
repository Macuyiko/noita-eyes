"""Private-label orbit certificates with one alignment exception or an opening bridge."""
from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent


def grouped(cells,skipped=()):
    parts=[]
    for group in cells:
        labels={(n,c) for n,i,c in group if (n,i) not in skipped}
        if not labels:continue
        for other in parts.copy():
            if other&labels:
                labels|=other
                parts.remove(other)
        parts.append(labels)
    return parts


def width(parts):
    return max((max(Counter(n for n,c in part).values()) for part in parts),default=0)


def main():
    source=HERE.parent/'data/corpus.json'
    full=json.loads(source.read_bytes())['full']
    assert sum(map(len,full.values()))==1036
    cols=[[(n,a+i,full[n][a+i]) for n,a in [('W1',34),('W1',64),('E2',39),('E2',74)]] for i in range(23)]
    opening=[[(n,i,full[n][i]) for n in ('E2','W1')] for i in range(1,25)]
    assert all(a[2]==b[2] for a,b in opening)
    parts=grouped(cols)
    large=next(p for p in parts if width([p])==9)
    core=[col for col in cols if (col[0][0],col[0][2]) in large]
    assert width([p for p in parts if p!=large])==2
    coords=[(n,i) for col in core for n,i,c in col]
    repairs={}
    for k in (3,4,5,8):
        for size in range(len(coords)+1):
            smaller=[s for s in combinations(coords,size) if width(grouped(core,s))<=k]
            if smaller:
                assert all(width(grouped(cols,s))<=k for s in smaller)
                repairs[k]=dict(deletions=size,count=len(smaller),first=smaller[0],mandatory=sorted(set.intersection(*(set(s) for s in smaller))))
                break
    single=[width(grouped(cols+[op])) for op in opening]
    certs=[]
    for raw,(op,w) in enumerate(zip(opening,single),1):
        if w<=9:continue
        p=next(p for p in grouped(cols+[op]) if (op[0][0],op[0][2]) in p)
        ids=[j for j,col in enumerate(cols) if (col[0][0],col[0][2]) in p]
        for k in range(len(ids)+1):
            sol=next((s for s in combinations(ids,k) if width(grouped([cols[i] for i in s]+[op]))>=10),None)
            if sol is not None:break
        certs.append(dict(raw=raw,label=op[0][2],width=w,min_columns=sol))
    prefix=width(grouped(cols+opening))
    print(repairs,certs,prefix)
    files=[source,Path(__file__)]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(columns=cols,large=sorted(large),core=[cols.index(c) for c in core],repairs=repairs,single=single,certificates=certs,full_prefix=prefix,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()
