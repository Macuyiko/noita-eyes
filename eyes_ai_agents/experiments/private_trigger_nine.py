"""Sparse single special head on the nine private decks and nine trimmed ties."""
from collections import defaultdict, Counter
from itertools import combinations,product
from pathlib import Path
import hashlib
import json
import numpy as np
from private_trigger_cores import partition,trim,fit,offsets
from private_phase_joint import equations
from private_period_clock import edges,analyze,INV,P,reduce_rows

HERE=Path(__file__).resolve().parent

def main():
    source=HERE.parent/'data/corpus.json';prior=HERE/'private_unit_clock.json'
    data=json.loads(source.read_bytes())['full'];assert sum(map(len,data.values()))==1036
    full=json.loads(prior.read_bytes())['registered']
    wins=[trim(data,z) if i<7 else z for i,z in enumerate(full)]
    op=edges(data,[])
    opening=[(p,i,q,i,1) for (p,c),i,(q,c2),_ in op]
    groups=partition(data,opening+wins)
    buckets=defaultdict(list)
    for group in groups:
        effect=tuple(sum(int(r==q and 1<=u<s)-int(r==p and 1<=u<t) for r,u in group)
                     for p,t,q,s,n in wins)
        if any(effect):buckets[len(group),effect].append(group)
    types=list(buckets)
    links=[(u,0,v,0) for u,_,v,_ in op]
    for i,(p,t,q,s,n) in enumerate(wins):
        links.extend(((p,data[p][t+k]),i,(q,data[q][s+k]),i+1) for k in range(n))
    eq,neq=equations(links,len(wins))
    b,parts,conflict=analyze(links,len(wins))
    assert conflict is None
    free=sorted(set(range(len(wins)))-set(reduce_rows(eq.copy(),INV,P)))
    dt=np.array([s-t for p,t,q,s,n in wins])
    baseline=dt[:,None]*np.arange(P)
    def compositions(left,start,choice):
        if not left:yield choice;return
        for i in range(start,len(types)):
            wt,ef=types[i]
            if wt<=left and choice.count(i)<len(buckets[types[i]]):
                yield from compositions(left-wt,i,choice+[i])
    first=None;results=[];rng=np.random.default_rng(1681)
    for nread in range(10):
        total=local=0;good=[]
        for choice in compositions(nread,0,[]):
            total+=1
            effects=sum((np.array(types[i][1]) for i in choice),np.zeros(len(wins),np.int64))
            deltas=(baseline+effects[:,None])%P
            legal=np.flatnonzero(np.all(eq@deltas%P==0,axis=0)&np.all(neq@deltas%P!=0,axis=0))
            if len(legal):
                local+=1
                good.append((choice,legal,deltas))
        print('reads',nread,'patterns',total,'pass',local,flush=True)
        results.append(dict(nread=nread,patterns=total,pass_patterns=local))
        if not good:continue
        viable=[]
        for choice,legal,deltas in good:
            def positions(j):
                by_panel=defaultdict(list)
                for group in buckets[types[j]]:
                    for p,t in group:by_panel[p].append(t)
                return {p:sorted(ts) for p,ts in by_panel.items()}
            viable.append(dict(choices=[positions(i) for i in choice],ordinary=legal.tolist()))
        results[-1]['viable']=viable
        tried=0;capped=0
        # The lower bound is exact for all smaller costs, even for zero-effect
        # trigger classes: deleting those cannot change the necessary test.
        for choice,legal,deltas in good:
            factors=[list(combinations(buckets[types[i]],cnt)) for i,cnt in Counter(choice).items()]
            for selections in product(*factors):
                tr={cell for group_tuple in selections for group in group_tuple for cell in group}
                assert len(tr)==nread
                cum={p:np.r_[0,np.cumsum([int((p,t) in tr) for t in range(len(row)-1)])] for p,row in data.items()}
                for a in legal:
                    tried+=1;a=int(a)
                    steps={p:((a*(np.arange(len(row))-1)+cum[p]-cum[p][1])%P).tolist() for p,row in data.items()}
                    pos=offsets(parts,deltas[free,a])
                    key,cap=fit(data,pos,steps,a,tr,budget=1500)
                    capped+=int(cap)
                    if key is not None:
                        for p,t,q,s,length in wins+opening:
                            assert key['decoded'][p][t:t+length]==key['decoded'][q][s:s+length]
                        first=dict(triggers=sorted(tr),key=key,
                                   used=len(set().union(*map(set,key['decoded'].values()))))
                        break
                    if tried>=2000:break
                if first or tried>=2000:break
            if first or tried>=2000:break
        results[-1].update(tried=tried,packing_caps=capped)
        break
    out=dict(records=results,witness=first,windows=wins,scope='All 1036 raw cells, all literal body openings, seven repeat-trimmed nonliteral matches and two literal stutters, single special head, arbitrary private decks, no structural guard. All data previously exposed.',
             hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,prior,Path(__file__),HERE/'private_trigger_cores.py',HERE/'private_phase_joint.py',HERE/'private_period_clock.py')})
    if first:
        decoded=first['key']['decoded']
        flanks=[]
        for (p,t,q,s,n),(_,a,_,b,k) in zip(full,wins):
            for i in range(n):
                if not a<=t+i<a+k:
                    flanks.append([p,t+i,q,s+i,decoded[p][t+i]==decoded[q][s+i]])
        out['unfitted_flanks']=flanks
        # Independent literal replay, with both encryption and decoding from
        # the same private origin, over every cell outside the fitted cores too.
        steps=first['key'];spec=steps['special'];ordinary=steps['ordinary']
        for p,row in data.items():
            pos=0;deck=steps['roots'][p]
            for t,(letter,c) in enumerate(zip(decoded[p],row,strict=True)):
                assert deck[(pos+letter)%P]==c
                assert (deck.index(c)-pos)%P==letter
                pos=(pos+(spec if letter==0 else ordinary))%P
    if first:out['key_sha256']=hashlib.sha256(json.dumps(first['key'],sort_keys=True).encode()).hexdigest()
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
    if first:print(first['triggers'],first['key']['ordinary'],first['used'])
if __name__=='__main__':main()
