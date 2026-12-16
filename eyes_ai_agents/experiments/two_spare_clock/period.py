from inputs import HERE,load_corpus
from itertools import combinations
def bounds(rows,P):
    if any(a==b for row in rows for a,b in zip(row,row[1:])):return [0]*P
    lim=[P]*P
    for r in rows:
        last={}
        for t,c in enumerate(r):
            if c in last:
                u=last[c];lim[u%P]=min(lim[u%P],t-u-2)
            last[c]=t
    return lim
def viable(lim):
    # Choose the earliest boundary, then accumulate alternating runs until wrap.
    P=len(lim)
    for first in range(P):
        paths={(first,0):()}
        for x in range(first,P):
            for parity in (0,1):
                path=paths.get((x,parity))
                if path is None:continue
                if parity and first+P-x<=lim[x]:return path+(x,)
                for y in range(x+1,min(P,x+lim[x]+1)):
                    paths.setdefault((y,parity^1),path+(x,))
    return None
if __name__=='__main__':
    for begin in (0,1):
        rows=[v[begin:] for v in load_corpus().values()]
        for p in range(2,138):
            w=viable(bounds(rows,p))
            if w:print(begin,p,w);break

