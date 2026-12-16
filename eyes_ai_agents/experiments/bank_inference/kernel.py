"""Repeated-token palette minimization; first events and q are absent."""
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import random
import time

spec=importlib.util.spec_from_file_location('n91_token_kernel',Path(__file__).resolve().parent.parent/'bank_tokens/tokens.py');T=importlib.util.module_from_spec(spec);spec.loader.exec_module(T)

def prepare(rows,n,H,label_order):
    assert set(label_order)==set(range(n))-{H} and len(label_order)==n-1
    index={b:i for i,b in enumerate(label_order)};events=[]
    for i,row in enumerate(rows):
        tokens=T.selected_tokens(row,H,n)
        for j,p in enumerate(T.masks(tokens)):
            assert p['token'] is not None,'Forbidden center selection'
            if p['first']:continue
            mask=sum(1<<index[b] for b in label_order if p['mask']>>b&1)
            events.append((index[p['token']],mask,mask.bit_count(),i,j))
    unique=sorted(set((1<<b,mask,count) for b,mask,count,_,__ in events))
    return events,unique

def cost(bank,events):
    left=0;right=0
    for bit,between,count in events:
        selected=(bank&between).bit_count()
        if bank&bit:left|=1<<(1+selected)
        else:right|=1<<(1+count-selected)
    return left.bit_count()+right.bit_count()

def fit(data):
    started=time.monotonic();n=data['n'];order=data['label_order'];events,unique=prepare(data['rows'],n,data['H'],order)
    rng=random.Random(data['seed']);movable=list(range(1,n-1));valid=((1<<(n-1))-1)^1
    temperature=[5*(.01**(i/19999)) for i in range(20000)]
    best=None;bestcost=10**9;history=[];initials=[];improvements=[];calls=0;proposals=0;accepts=0;done=True
    for restart in range(8):
        if time.monotonic()-started>=180:done=False;break
        bank=rng.getrandbits(n-1)&valid;score=cost(bank,unique);calls+=1;initials.append(dict(restart=restart,bank=str(bank),cost=score))
        if score<bestcost:
            best,bestcost=bank,score;improvements.append(dict(call=calls,bank=str(bank),cost=score))
        for step in range(20000):
            if time.monotonic()-started>=180:done=False;break
            other=bank^(1<<rng.choice(movable));u=rng.random();new=cost(other,unique);calls+=1;proposals+=1
            if new<=score or u<math.exp((score-new)/temperature[step]):bank,score=other,new;accepts+=1
            if score<bestcost:
                best,bestcost=bank,score;improvements.append(dict(call=calls,bank=str(bank),cost=score))
            if (step+1)%1000==0:history.append(dict(restart=restart,step=step+1,bank=str(bank),cost=score,best=str(best),best_cost=bestcost,calls=calls,accepts=accepts))
        if not done:break
    assert calls<=160008 and proposals<=160000
    return dict(status='COMPLETE_SCHEDULE' if done else 'UNKNOWN_WALL',best_bank=str(best) if best is not None else None,best_cost=bestcost,
        left=sorted(b for i,b in enumerate(order) if best is not None and best>>i&1),events=len(events),unique_events=len(unique),
        abstract_events_sha256=hashlib.sha256(json.dumps(unique,separators=(',',':')).encode()).hexdigest(),initials=initials,improvements=improvements,
        history=history,cost_calls=calls,proposals=proposals,accepts=accepts,elapsed=time.monotonic()-started,global_optimum_claim=False)
