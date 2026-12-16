"""N81 adds explicit conditional slot equalities to immutable N79 model."""
import hashlib
import sys
from pathlib import Path

PRIOR=Path(__file__).resolve().parent.parent/'interior_recency'
sys.path.insert(0,str(PRIOR))
import model as previous


def build(rows,n,cap,alignments):
    m,p,k,active,slots,counts=previous.build(rows,n,cap)
    total=0
    for a,s,b,t,length in alignments:
        assert 0<=a<len(rows) and 0<=b<len(rows) and s>=0 and t>=0
        assert s+length<=len(rows[a]) and t+length<=len(rows[b])
        for offset in range(length):
            m.Add(slots[a][s+offset]==slots[b][t+offset]);total+=1
    return m,p,k,active,slots,dict(counts,selector_equalities=total)


def literal(deck,k,row):
    current=list(deck);out=[]
    for c in row:
        pos=current.index(c)
        if pos==k:return None
        out.append(pos);current.pop(pos);current.insert(k,c)
    return out


def oracle(rows,alignments):
    import itertools
    for deck in itertools.permutations(range(4)):
        for k in range(4):
            values=[literal(deck,k,r) for r in rows]
            if any(v is None for v in values):continue
            if len(set(x for v in values for x in v))>2:continue
            if all(values[a][s:s+n]==values[b][t:t+n] for a,s,b,t,n in alignments):return True
    return False


def copy_plain(rows,alignments):
    offsets=[];at=0
    for row in rows:offsets.append(at);at+=len(row)
    flat=[x for row in rows for x in row];parent=list(range(at))
    def find(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    for a,s,b,t,n in alignments:
        for i in range(n):
            x,y=find(offsets[a]+s+i),find(offsets[b]+t+i)
            parent[max(x,y)]=min(x,y)
    result=[]
    for i,row in enumerate(rows):result.append([flat[find(offsets[i]+j)] for j in range(len(row))])
    return result
