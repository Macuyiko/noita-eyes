"""Refit both trigger locations, the two cuts and all private decks on omitted cells."""
from collections import defaultdict
from itertools import combinations,product
from pathlib import Path
import hashlib
import json
import numpy as np
from numba import njit
from private_period_clock import edges,P
from trigger_flank_maximum import Refitter

HERE=Path(__file__).resolve().parent

def projection(data,links,locations):
    # origin(c) = shared read position + a*t + number of prior triggers.
    # Columns are a followed by candidate trigger-indicator coordinates.
    times={}
    for p,row in data.items():
        pr=np.zeros((len(row),len(locations)+1),np.int64)
        pr[:,0]=np.arange(len(row))
        for j,(q,u) in enumerate(locations,1):
            if p==q:pr[u+1:,j]=1
        times[p]=pr
    adj=defaultdict(list)
    for p,t,q,s in links:
        u,v=(p,data[p][t]),(q,data[q][s])
        delta=times[q][s]-times[p][t]
        adj[u].append((v,delta));adj[v].append((u,-delta))
    eq=[];neq=[];seen=set()
    for start in adj:
        if start in seen:continue
        pos={start:np.zeros(len(locations)+1,np.int64)};queue=[start]
        for u in queue:
            for v,d in adj[u]:
                z=pos[u]+d
                if v not in pos:pos[v]=z;queue.append(v)
                elif np.any(z!=pos[v]):eq.append(z-pos[v])
        seen.update(pos)
        neq.extend(pos[u]-pos[v] for u,v in combinations(pos,2) if u[0]==v[0])
    def array(rows):
        if not rows:return np.zeros((0,len(locations)+1),np.int64)
        return np.unique(np.array(rows)%P,axis=0)
    return array(eq),array(neq)

@njit
def filter_configs(eq,neq,configs,disabled,keep):
    out=[]
    for k in range(len(configs)):
        a,i,j=configs[k]
        if disabled[k]&keep:continue
        ok=True
        for row in eq:
            if (a*row[0]+row[i]+row[j])%83!=0:ok=False;break
        if not ok:continue
        for row in neq:
            if (a*row[0]+row[i]+row[j])%83==0:ok=False;break
        if ok:out.append(k)
    return out

def main():
    source=HERE.parent/'data/corpus.json';prior=HERE/'private_trigger_nine.json'
    old=HERE/'trigger_flank_maximum.json'
    d=json.loads(source.read_bytes())['full'];assert sum(map(len,d.values()))==1036
    r=json.loads(prior.read_bytes())
    flanks=[tuple(z[:4]) for z in r['unfitted_flanks']]
    links=[(p,t,q,s) for (p,c),t,(q,f),s in edges(d,r['windows'])]
    locs=[];configs=[];disabled=[]
    for choice in r['records'][-1]['viable']:
        pools=[[(p,t) for p,ts in item.items() for t in ts] for item in choice['choices']]
        for events in product(*pools):
            assert len(set(events))==2
            for u in events:
                if u not in locs:locs.append(u)
            mask=sum(1<<k for k,(p,t,q,s) in enumerate(flanks) if ((p,t) in events)!=((q,s) in events))
            for a in choice['ordinary']:
                configs.append([a,locs.index(events[0])+1,locs.index(events[1])+1]);disabled.append(mask)
    configs=np.array(configs,np.int64);disabled=np.array(disabled,np.int64)
    assert len(set(map(tuple,configs)))==len(configs)
    # Check the whole retained grid against the base (before any flank fits).
    eq,neq=projection(d,links,locs)
    assert len(filter_configs(eq,neq,configs,disabled,0))==len(configs)
    records=[];answers=[];probes=0
    for drops in (0,1,2):
        tried=projected=capped=0;by_omission=[]
        for omit in combinations(range(len(flanks)),drops):
            kept=[f for k,f in enumerate(flanks) if k not in omit]
            mask=sum(1<<k for k in range(len(flanks)) if k not in omit)
            eq,neq=projection(d,links+kept,locs)
            live=filter_configs(eq,neq,configs,disabled,mask)
            tried+=1;projected+=len(live)
            runs=0;answer=None;unknown=0
            for k in live:
                a,i,j=map(int,configs[k])
                tr={locs[i-1],locs[j-1]}
                ref=Refitter(d,r['windows'],tr,a)
                status,key=ref.probe(kept,True);probes+=1;runs+=1
                unknown+=int(status=='unknown')
                capped+=int(status=='unknown')
                if key:
                    actual=[u for u,(p,t,q,s) in enumerate(flanks) if key['decoded'][p][t]!=key['decoded'][q][s]]
                    assert set(actual).issubset(omit)
                    answer=dict(omit=list(omit),actual=actual,triggers=sorted(tr),key=key,
                                key_sha256=hashlib.sha256(json.dumps(key,sort_keys=True).encode()).hexdigest())
                    answers.append(answer);break
                if runs==12:break
            by_omission.append(dict(omitted=omit,linear=len(live),searched=runs,unknown=unknown,physical=bool(answer)))
        records.append(dict(drops=drops,subsets_tried=tried,projected_configurations=projected,capped=capped,by_omission=by_omission))
        print(records[-1],flush=True)
        if answers:break
    # Positive projection control on the complete independently replayed
    # maximum for the original frozen trigger sites.
    oldbest=json.loads(old.read_bytes())['maximum']
    eq,neq=projection(d,links+[flanks[k] for k in oldbest['chosen']],locs)
    cfg=next(k for k,(a,i,j) in enumerate(configs) if a==1 and
             {locs[i-1],locs[j-1]}=={('W1',60),('W4',21)})
    assert cfg in filter_configs(eq,neq,configs,disabled,sum(1<<k for k in oldbest['chosen']))
    out=dict(records=records,witnesses=answers,configs=len(configs),locations=locs,scope='All N1681 retained two-trigger configurations; distinct cuts normalized in F83; clipped windows plus individual flanks; no universal guard, exposed data.',
             hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,prior,old,Path(__file__),HERE/'trigger_flank_maximum.py')})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
    for answer in answers:print('step, triggers, misses',answer['key']['ordinary'],answer['triggers'],[flanks[k] for k in answer['actual']])
if __name__=='__main__':main()
