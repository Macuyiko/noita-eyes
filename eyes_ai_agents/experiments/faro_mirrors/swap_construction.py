"""Construct a bounded-swap clock by placing the required heads at each step."""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
from swap_predictions import ROOT, history


def construct(rows,windows,skip):
    incoming=defaultdict(set)
    for p,i,r,j,n in windows:
        for k in range(skip,n):
            incoming[j+k].add((p,i+k,r))
    reads={p:history(row)[0] for p,row in rows.items()}
    deck=[66]+[q for q in range(83) if q!=66]
    chart={q:i for i,q in enumerate(deck[1:])}
    decks={p:deck.copy() for p in rows}
    heads={}
    steps=[]
    for t in range(2,max(map(len,rows.values()))):
        targets=[(reads[r][t],heads[p,i]) for p,i,r in sorted(incoming[t])]
        if len(set(targets))!=len({q for q,h in targets}) or len(set(targets))!=len({h for q,h in targets}):
            return dict(conflict=t,targets=targets)
        moves=[]
        for q,h in targets:
            old=chart[q]
            if old!=h:
                other=next(v for v,pos in chart.items() if pos==h)
                chart[q],chart[other]=h,old
                moves.append((old,h))
        steps.append(moves)
        for p,row in rows.items():
            if t>=len(row):
                continue
            state=decks[p]
            for a,b in moves:
                state[a+1],state[b+1]=state[b+1],state[a+1]
            head=chart[reads[p][t]]
            heads[p,t]=head
            state[0],state[head+1]=state[head+1],state[0]
            assert state[0]==row[t]
        assert all(heads[p,i]==heads[r,t] for p,i,r in incoming[t])
    return dict(moves_before_raw2_onward=steps,swap_counts=dict(Counter(map(len,steps))),
                used_heads=len(set(heads.values())),key_sha256=hashlib.sha256(json.dumps([deck,steps]).encode()).hexdigest())


if __name__=='__main__':
    path=ROOT/'data/corpus.json'
    rel=ROOT/'data/relations.json'
    rows=json.loads(path.read_text())['full']
    windows=json.loads(rel.read_text())['windows']
    result={}
    for name,ws in [('two', [w for w in windows if w[:2]==['E4',68] and w[2] in ('E5','W4')]),('all',windows)]:
        for skip in (0,1):
            r=construct(rows,ws,skip)
            result[name+str(skip)]=r
            print(name,skip,r.get('conflict'),r.get('swap_counts'),r.get('used_heads'))
        # At 71 the two target panels use the same initial-slot token, hence
        # their equal-input premises require the two E4 source heads to agree.
        assert history(rows['E5'])[0][71]==history(rows['W4'])[0][71]
        r=construct(rows,ws+[['E4',68,'E4',70,1]],0)
        result[name+'_full_with_implied_tie']=r
        print(name,'implied',r.get('conflict'),r.get('swap_counts'),r.get('used_heads'))
    result['hashes']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [path,rel,Path(__file__),Path(__file__).with_name('swap_predictions.py')]}
    Path(__file__).with_suffix('.json').write_text(json.dumps(result))
