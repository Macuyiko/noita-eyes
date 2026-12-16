"""Exact mixed-header paired reading of one literal CT opening with one PT difference."""
import hashlib
import itertools
import json
from pathlib import Path
import numpy as np
from numba import njit
from class_return_capacity import ROOT,build
from bank_excursion_join import assign


@njit
def mask_search(seqs,classes,maps,labels,headers,free_headers):
    # Choose the two readable positions of the untouched auxiliary bank first;
    # only try the second bank if every observed symbol keeps a legal origin.
    n=len(seqs)
    for c in range(40,60):
        for e in range(c+1,60):
            d=np.ones((83,83),np.bool_)
            alive=True
            for t in range(n):
                z=seqs[t]
                for u in range(83):
                    x,y=maps[t,0,u],maps[t,1,u]
                    yes=(x//20==classes[t,0] and y//20==classes[t,1]
                         and (x==y)==classes[t,2])
                    if x>=40 and x!=c and x!=e: yes=False
                    if y>=40 and y!=c and y!=e: yes=False
                    d[z,u]&=yes
                if not np.any(d[z]):
                    alive=False
                    break
            if not alive: continue
            for a in range(20,40):
                for b in range(a+1,40):
                    dom=d.copy()
                    for t in range(n):
                        if classes[t,0]!=1 and classes[t,1]!=1: continue
                        z=seqs[t]
                        for u in range(83):
                            x,y=maps[t,0,u],maps[t,1,u]
                            if classes[t,0]==1 and x!=a and x!=b: dom[z,u]=False
                            if classes[t,1]==1 and y!=a and y!=b: dom[z,u]=False
                    if len(headers):
                        for z in headers[1:]:
                            dom[z,20:]=False
                        z=headers[0]
                        tmpa,tmpb=dom[z,a],dom[z,b]
                        dom[z,:]=False
                        dom[z,a],dom[z,b]=tmpa,tmpb
                    for z in free_headers:
                        va,vb,vc,ve=dom[z,a],dom[z,b],dom[z,c],dom[z,e]
                        dom[z,20:]=False
                        dom[z,a],dom[z,b],dom[z,c],dom[z,e]=va,vb,vc,ve
                    ok,slot=assign(dom,labels)
                    if ok: return slot,np.array([a,b,c,e])
    return np.full(83,-1),np.full(4,-1)


def solve(row,rows,cap,headers=(),free_headers=()):
    row=np.asarray(row)
    headers=np.array(headers,dtype=np.int64)
    free_headers=np.array(free_headers,dtype=np.int64)
    labels=np.unique(np.concatenate((row,headers,free_headers)))
    seqpath=[]
    mappath=[]
    stats=[0,0]
    def visit(maps,i,errors,domains):
        stats[0]+=1
        if i==len(row):
            stats[1]+=1
            slots,markers=mask_search(row,np.array(seqpath),np.array(mappath),labels,headers,free_headers)
            if markers[0]<0:
                return None
            deck=np.full(83,-1)
            deck[slots[labels]]=labels
            deck[deck<0]=sorted(set(range(83))-set(labels))
            if len(headers):
                assert deck.tolist().index(headers[0]) in markers[:2]
                assert all(deck.tolist().index(z)<20 for z in headers[1:])
            assert all(deck.tolist().index(z)<20 or deck.tolist().index(z) in markers for z in free_headers)
            heads=[]
            for k in range(2):
                chart=deck[np.argsort(rows[k])]
                pt=[]
                for z in row:
                    h=int(np.flatnonzero(chart==z)[0])
                    assert h<20 or h in markers
                    pt.append(h)
                    chart=chart[np.argsort(rows[h//20])]
                heads.append(pt)
            diffs=[i+1 for i,(x,y) in enumerate(zip(*heads)) if x!=y]
            assert len(diffs)<=cap
            return dict(deck=deck.tolist(),heads=heads,markers=markers.tolist(),different=diffs)
        x,y=maps
        tags={(int(a//20),int(b//20),bool(a==b)) for a,b in zip(x,y) if max(a,b)<60 and (a==b or errors<cap)}
        for a,b,eq in sorted(tags,key=lambda z:(not z[2],z)):
            valid=(x//20==a)&(y//20==b)&((x==y)==eq)
            z=row[i]
            opts=domains.get(z,valid)&valid
            if not np.any(opts):
                continue
            child=domains.copy()
            child[z]=opts
            seqpath.append((a,b,int(eq)))
            mappath.append(maps)
            out=visit(np.stack([rows[a,x],rows[b,y]]),i+1,errors+int(not eq),child)
            seqpath.pop()
            mappath.pop()
            if out: return out
        return None
    answer=visit(rows[:2],0,0,{})
    return dict(fit=answer,nodes=stats[0],complete_paths_checked=stats[1])


if __name__=='__main__':
    cp=ROOT/'data/corpus.json'
    data=json.loads(cp.read_text())['full']
    assert sum(map(len,data.values()))==1036
    rows,cls=build(83,[20]*3)
    rows=np.array(rows)
    # Construct two mixed-header decks whose first body read differs; then
    # read matching positions in the untouched bank as long as cards agree.
    rng=np.random.default_rng(1410)
    charts=[np.argsort(rows[k]) for k in range(2)]
    p=[]
    for t in range(20):
        if t==0:
            a,b=0,20
        else:
            options=[h for h in (40,44) if charts[0][h]==charts[1][h]]
            if not options: break
            a=b=rng.choice(options)
        assert charts[0][a]==charts[1][b]
        p.append(int(charts[0][a]))
        for k,h in enumerate((a,b)):
            charts[k]=charts[k][np.argsort(rows[h//20])]
    fixed=solve(p,rows,1)
    assert fixed['fit']
    result={}
    for panel,n in [('E1',24),('E4',20)]:
        actual=data[panel][1:n+1]
        for budget in [0,1]:
            outcome=solve(actual,rows,budget)
            result[f'{panel}/{budget}']=outcome
            print(panel,budget,outcome['fit'] and outcome['fit']['different'],outcome['complete_paths_checked'],flush=True)
    for panel,(exception,a,b),n in [('E1',('W1','E1','E2'),24),('E4',('E4','W4','E5'),20)]:
        headers=tuple(data[p][0] for p in (exception,a,b))
        out=solve(data[panel][1:n+1],rows,2,headers,[s[0] for k,s in data.items() if k not in (exception,a,b)])
        result[f'{panel}/2/actual_headers']=out
        print(panel,'two differences with pinned headers',out['fit'] and out['fit']['different'],flush=True)
    me=Path(__file__).resolve()
    me.with_suffix('.json').write_text(json.dumps(dict(results=result,plant=p,seed=1410,
        coords='E1 raw[1:25) and E4 raw[1:21); start just after two bank updates on one common deck; actual header labels are free in this relaxation',
        key_sha256=hashlib.sha256(json.dumps([cls,rows.tolist()]).encode()).hexdigest(),
        hashes={str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in [cp,me,me.with_name('class_return_capacity.py'),me.with_name('bank_excursion_join.py')]})))
