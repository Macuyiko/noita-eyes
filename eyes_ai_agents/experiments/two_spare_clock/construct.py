from period import bounds,viable
from inputs import HERE,ROOT,load_corpus
from itertools import product
from pathlib import Path
import json,hashlib
def fits(row,clock,phase):
    hold=[-1,-1];forbid=[set(),set()]
    for i,c in enumerate(row):
        if c in hold:return None
        for j in (0,1):
            if hold[j]==-1:forbid[j].add(c)
        hold[clock[(i+phase)%len(clock)]]=c
    return forbid
def physical(rows,clock,phases,hs,perm=None):
    init=sorted(set(range(83))-set(hs));perm=list(range(81)) if perm is None else perm
    words=[]
    for row,off in zip(rows,phases,strict=True):
        deck=init.copy();hold=list(hs);w=[]
        for t,c in enumerate(row):
            h=deck.index(c);w.append(h);j=clock[(t+off)%len(clock)]
            hold[j],deck[h]=deck[h],hold[j];old=deck.copy()
            for i,v in enumerate(perm):deck[v]=old[i]
        d=init.copy();hld=list(hs);ct=[]
        for t,h in enumerate(w):
            j=clock[(t+off)%len(clock)];ct.append(d[h]);d[h],hld[j]=hld[j],d[h]
            permuted=[None]*81
            for i,v in enumerate(perm):permuted[v]=d[i]
            d=permuted
        assert ct==row;words.append(w)
    return dict(init=init+list(hs),perm=perm,clock=clock,phases=phases,words=words)
def candidate(rows,clock,free):
    tables=[[fits(r,clock,p) for p in (range(len(clock)) if free else [0])] for r in rows]
    if any(not any(x is not None for x in table) for table in tables):return
    for a in range(83):
        for b in range(83):
            if a==b:continue
            phases=[]
            for table in tables:
                off=next((i for i,v in enumerate(table) if v is not None and a not in v[0] and b not in v[1]),None)
                if off is None:break
                phases.append(off)
            else:return physical(rows,clock,phases,[a,b])
def bits_from_cuts(cuts,P):
    clock=[0]
    for i in range(P-1):clock.append(clock[-1]^(i in cuts))
    assert (clock[-1]!=clock[0])==((P-1) in cuts)
    return clock
def main():
    results={}
    for begin in (0,1):
        rows=[r[begin:] for r in load_corpus().values()]
        for p in range(2,29):
            lim=bounds(rows,p);cuts=viable(lim)
            if cuts:break
        assert p==28
        clock=bits_from_cuts(cuts,p);common=candidate(rows,clock,False);assert common
        private=None
        for n in range(2,16):
            for tail in product((0,1),repeat=n-1):
                w=[0,*tail]
                if any(w) and (private:=candidate(rows,w,True)):break
            if private:break
        assert private
        results[begin]=dict(common=common,free_phase=private)
        print(begin,'common',p,clock,'phase-free',n,private['clock'],private['phases'])
    (HERE/'witnesses.json').write_text(json.dumps(results))
if __name__=='__main__':main()
