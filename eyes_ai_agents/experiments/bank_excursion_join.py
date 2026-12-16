"""Maximum common-chart upper-trio opening with at most two non-A reads per panel."""
import hashlib
import itertools
import json
from pathlib import Path
import numpy as np
from numba import njit
from bank_excursions import ROOT,build,augment


@njit
def domain(seq,actions,rows):
    deck=np.arange(83)
    out=np.ones((83,83),np.bool_)
    for t,a in enumerate(actions):
        c=seq[t]
        mask=np.zeros(83,np.bool_)
        for i in range(20*a,20*a+20):
            mask[deck[i]]=1
        out[c]&=mask
        nxt=np.empty_like(deck)
        for i,j in enumerate(rows[a]):
            nxt[j]=deck[i]
        deck=nxt
    return out


@njit
def assign(dom,labels):
    owner=np.full(83,-1)
    slots=np.full(83,-1)
    seen=np.empty(83,np.bool_)
    for c in labels:
        seen[:]=0
        if not augment(c,dom,owner,slots,seen):
            return False,slots
    return True,slots


def solve(data,rows,n):
    seqs=[np.array(data[p][1:n+1]) for p in ('E1','W1','E2')]
    labels=np.unique(seqs)
    local=[np.unique(s) for s in seqs]
    stats=[0,0,0]
    def combine(options):
        for (a,da),(b,db) in itertools.product(*options[:2]):
            d=da&db
            if not assign(d,labels)[0]:
                continue
            for c,dc in options[2]:
                stats[2]+=1
                ok,slots=assign(d&dc,labels)
                if ok:
                    deck=np.full(83,-1)
                    deck[slots[labels]]=labels
                    deck[deck<0]=sorted(set(range(83))-set(labels))
                    read=[]
                    for s,actions in zip(seqs,(a,b,c)):
                        current=deck.copy()
                        heads=[]
                        for x,bank in zip(s,actions):
                            h=int(np.flatnonzero(current==x)[0])
                            assert h//20==bank
                            heads.append(h)
                            current=current[np.argsort(rows[bank])]
                        assert sum(h//20!=0 for h in heads)<=2
                        read.append(heads)
                    return dict(deck=deck.tolist(),heads=read)
    for common_count in [1,2]:
        for positions in itertools.combinations(range(24),common_count):
            for extra in ([()] if common_count==1 else [(1,),(2,)]):
                base=np.zeros(n,dtype=int)
                base[list(positions)]=(1,*extra)
                opening=domain(seqs[0][:24],base[:24],rows)
                if not assign(opening,np.unique(seqs[0][:24]))[0]:
                    continue
                stats[0]+=1
                schedules=[base]
                if common_count==1:
                    for i,bank in itertools.product(range(24,n),(1,2)):
                        arr=base.copy()
                        arr[i]=bank
                        schedules.append(arr)
                opts=[]
                for s,used in zip(seqs,local):
                    candidates=[]
                    for a in schedules:
                        d=domain(s,a,rows)
                        if assign(d,used)[0]:
                            candidates.append((a,d))
                    opts.append(candidates)
                    if not candidates:
                        break
                if len(opts)==3:
                    stats[1]+=1
                    fit=combine(opts)
                    if fit:
                        return fit,stats
    return None,stats


if __name__=='__main__':
    cp=ROOT/'data/corpus.json'
    data=json.loads(cp.read_text())['full']
    assert sum(map(len,data.values()))==1036
    rows,cls=build(83,[20]*3)
    rows=np.array(rows)
    seq=np.array(data['E1'][1:25])
    assert not assign(domain(seq,np.zeros(24,dtype=int),rows),np.unique(seq))[0]
    lo,hi=24,51
    reports={}
    while lo+1<hi:
        n=(lo+hi)//2
        found,stats=solve(data,rows,n)
        reports[n]=dict(fit=found,stats=stats)
        print(n,bool(found),stats,flush=True)
        if found:
            lo=n
        else:
            hi=n
    witness=reports[lo]['fit']
    extension={}
    for n in range(lo+1,51):
        opts=[]
        labels=np.unique([data[p][1:n+1] for p in ('E1','W1','E2')])
        for p,h in zip(('E1','W1','E2'),witness['heads']):
            seq=np.array(data[p][1:n+1])
            base=np.zeros(n,dtype=int)
            base[:lo]=np.array(h)//20
            choices=[]
            for i,bank in [(-1,0),*itertools.product(range(lo,n),(1,2))]:
                a=base.copy()
                if i>=0:
                    a[i]=bank
                d=domain(seq,a,rows)
                if assign(d,np.unique(seq))[0]:
                    choices.append((a,d))
            opts.append(choices)
        for choice in itertools.product(*opts):
            ok,slots=assign(choice[0][1]&choice[1][1]&choice[2][1],labels)
            if ok:
                deck=np.full(83,-1)
                deck[slots[labels]]=labels
                deck[deck<0]=sorted(set(range(83))-set(labels))
                for p,(a,_) in zip(('E1','W1','E2'),choice):
                    chart=deck.copy()
                    for label,bank in zip(data[p][1:n+1],a):
                        assert int(np.flatnonzero(chart==label)[0])//20==bank
                        chart=chart[np.argsort(rows[bank])]
                extension[n]=dict(actions=[a.tolist() for a,_ in choice],deck=deck.tolist())
                break
        if n not in extension:
            break
    print('extensions of selected schedule',list(extension),flush=True)
    me=Path(__file__).resolve()
    result=dict(extensions=extension,maximum_tested_fit=lo,first_failure=hi if hi<=50 else None,checks=reports,
        coords='all three raw[1:n+1), common deck; shared first24 excluded zero-exception case; retrospective',
        hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [cp,me,me.with_name('bank_excursions.py'),me.with_name('class_return_capacity.py')]})
    me.with_suffix('.json').write_text(json.dumps(result))
