from paths import *
def filtered(raw,omit):
    parent=list(range(83))
    for m,(i,s,j,t,n) in enumerate(spec):
        for k in range(1,n):
            if (m,k)==omit:continue
            a,b=parent[raw[i][s+k]],parent[raw[j][t+k]]
            parent=[a if v==b else v for v in parent]
    return [sorted(i for i,v in enumerate(parent) if v==x) for x in sorted(set(parent))]
if __name__=='__main__':
    raw=list(load_corpus().values());r={}
    for off in (0,1):
        rows=[v[off:] for v in raw]
        for m,(_,i,_,j,n) in enumerate(spec):
            for k in range(1,n):
                g=filtered(raw,(m,k));pool,_=peel(rows,g);r[m,k]=len(pool)
        from collections import Counter
        print(off,Counter(r.values()))
