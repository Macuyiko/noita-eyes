"""Third-panel test of fixed local relabelings, with template-preserving controls."""
import hashlib
import json
import random
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CORPUS = HERE.parents[1] / "data/corpus.json"
SEEDS = [('E2',39,'E2',74,32), ('E4',57,'E5',58,33),
         ('E4',68,'W4',71,34), ('W1',33,'W1',63,33)]


def freeze(rows, seed):
    a,i,b,j,n = seed
    m = {}
    for t in range(n):
        x,y=rows[a][i+t],rows[b][j+t]
        assert m.setdefault(x,y)==y and len(set(m.values()))==len(m)
        if t+1-len(m)>=3 and sum(k!=v for k,v in m.items())>=6:
            break
    else:
        raise ValueError('training prefix too short')
    k=t+1
    for t in range(k,min(len(rows[a])-i,len(rows[b])-j)):
        x,y=rows[a][i+t],rows[b][j+t]
        if x in m and m[x]!=y:
            return m,k,t
    return m,k,None


def search(rows, m):
    lookup=np.full(83,-1)
    for x,y in m.items():
        lookup[x]=y
    scores=Counter()
    best=None
    totals=Counter()
    for a,x in rows.items():
        px=lookup[x]
        for b,y in rows.items():
            if a==b:
                continue
            h,w=len(x)-17,len(y)-17
            right=(px[:,None]==y) & (px[:,None]!=x[:,None])
            wrong=(px[:,None]>=0) & (px[:,None]!=y)
            count=np.zeros((h,w),dtype='uint8')
            invalid=np.zeros((h,w),dtype=bool)
            for t in range(6):
                count+=right[t:t+h,t:t+w]
                invalid|=wrong[t:t+h,t:t+w]
            for i,j in zip(*np.where((count>=2)&~invalid)):
                i,j=int(i),int(j)
                if len({x[i+t] for t in range(6) if right[i+t,j+t]})<2:
                    continue
                hits=set()
                for t in range(6,18):
                    cx,cy=int(x[i+t]),int(y[j+t])
                    if cx not in m:
                        totals['abstain']+=1
                    elif m[cx]!=cy:
                        totals['wrong']+=1
                        break
                    elif cx!=cy:
                        hits.add(cx)
                        totals['correct_nonidentity']+=1
                    else:
                        totals['correct_identity']+=1
                scores[len(hits)]+=1
                if best is None or len(hits)>best[0]:
                    best=(len(hits),a,i,b,j)
    return dict(maximum=best[0] if best else 0,best=best,scores=dict(scores),totals=dict(totals))


def main():
    rows=json.loads(CORPUS.read_bytes())['full']
    # A return after a known error, followed by prospective nonidentity hits.
    a=list(range(18)); m={x:x+30 for x in a}
    b=[m[x] for x in a]
    b[9]=82
    fixture=search({'a':np.array(a),'b':np.array(b)},m)
    assert fixture['maximum']==3 and fixture['totals']['wrong']==1
    output=[]
    for seed in SEEDS:
        m,k,failure=freeze(rows,seed)
        item=dict(seed=seed,prefix=k,failure_offset=failure,map=m)
        if failure is not None:
            evaluation={n:np.array(v) for n,v in rows.items() if n not in (seed[0],seed[2])}
            a,i,b,j,_=seed
            later=[]
            for t in range(failure+1,min(len(rows[a])-i,len(rows[b])-j)):
                x,y=rows[a][i+t],rows[b][j+t]
                later.append('abstain' if x not in m else 'wrong' if m[x]!=y
                             else 'identity' if x==y else 'hit')
            item['same_diagonal_after_error']=dict(Counter(later))
            # Plant an independent third/fourth-panel recurrence while preserving the
            # real training prefix and interruption. Require exact forecast recovery.
            planted={n:r.copy() for n,r in evaluation.items()}
            left,right=list(planted)[:2]
            symbols=[x for x in m if x!=m[x]][:6]
            word=(symbols*3)[:18]
            planted[left][8:26]=word
            planted[right][15:33]=[m[x] for x in word]
            assert search(planted,m)['maximum']>=6
            target=search(evaluation,m)
            controls=[]
            for trial in range(63):
                p=list(range(83))
                random.Random(1357000+trial).shuffle(p)
                # Conjugating the map equals permuting all evaluation panels together.
                controls.append(search(evaluation,{p[x]:p[y] for x,y in m.items()}))
            item.update(target=target,controls=controls)
            print(seed[0:4],k,failure,target['maximum'],target['scores'],flush=True)
        output.append(item)
    applicable=[d for d in output if 'target' in d]
    assert applicable
    target=max(d['target']['maximum'] for d in applicable)
    controls=[max(d['controls'][j]['maximum'] for d in applicable) for j in range(63)]
    print('family maxima',target,Counter(controls),flush=True)
    (HERE/'result.json').write_text(json.dumps(dict(cases=output,target=target,control_maxima=controls,
        corpus_sha256=hashlib.sha256(CORPUS.read_bytes()).hexdigest(),
        code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        coordinates='raw zero-based; anchor length 6 followed by up to 12 forecast cells',
        exposure='all target panels and original seed windows previously inspected'),indent=2)+'\n')


if __name__=='__main__':
    main()
