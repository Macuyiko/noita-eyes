"""Contradictions and minimum substitutions under a frozen partial bijection."""
from collections import Counter
from functools import lru_cache
import hashlib,itertools,json,random
from pathlib import Path
HERE=Path(__file__).resolve().parent

def analyze(mapping,src,dst):
    claimed=set(mapping.values())
    unknown={}
    points=[]
    inverse=[]
    for i,(x,y) in enumerate(zip(src,dst,strict=True)):
        if x in mapping:
            if mapping[x]!=y:points.append(i)
        elif y in claimed:inverse.append(i)
        else:unknown.setdefault(x,Counter())[y]+=1
    options=list(unknown.values())
    @lru_cache(None)
    def best(i,used):
        if i==len(options):return 0
        return max([best(i+1,used)]+[n+best(i+1,used|1<<y) for y,n in options[i].items() if not (used>>y)&1])
    eligible=sum(sum(c.values()) for c in options)
    repairs=len(points)+len(inverse)+eligible-best(0,0)
    forward=dict(mapping);backward={v:k for k,v in mapping.items()}
    first=None
    for i,(x,y) in enumerate(zip(src,dst)):
        if forward.get(x,y)!=y or backward.get(y,x)!=x:
            first=i
            break
        forward[x]=y;backward[y]=x
    return dict(point_errors=points,negative_errors=inverse,repairs=repairs,first=first,
                unseen=sum(x not in mapping for x in src))

def main():
    source=HERE.parent/'data/corpus.json'
    prior=HERE/'forward_eye_prediction.json'
    pr=json.loads(prior.read_bytes())
    o=json.loads(source.read_bytes());rows=[o['full'][s] for s in o['names']]
    rng=random.Random(1871)
    for _ in range(100):
        p=rng.sample(range(5),5);m={0:p[0],1:p[1]}
        a=rng.choices(range(5),k=8);b=rng.choices(range(5),k=8)
        brute=min(sum(word[x]!=y for x,y in zip(a,b)) for word in itertools.permutations(range(5)) if all(word[x]==y for x,y in m.items()))
        assert analyze(m,a,b)['repairs']==brute
    results=[]
    for e in pr['frozen']:
        j,i,t,p=e['j'],e['i'],e['start'],e['source']
        pred=next(v for v in pr['target'] if (v['j'],v['t'])==(j,t))
        n=pred['length']
        m=dict(zip(rows[i][p-n:p],rows[j][t-n:t]))
        assert len(set(m.values()))==len(m)
        a,b=rows[i][p:p+16],rows[j][t:t+16]
        assert len(a)==len(b)==16
        actual=analyze(m,a,b)
        assert [t+d for d in actual['point_errors']]==[c['raw'] for c in e['calls'] if not c['hit']]
        controls=[]
        for shift in range(1,15):
            shuffled=a[:1]+a[1+shift:]+a[1:1+shift]
            controls.append(analyze(m,shuffled,b)['repairs'])
        results.append(dict(i=i,j=j,source=p,start=t,training=n,assigned=len(m),actual=actual,
                            rotated_tail_repairs=controls))
    # Audit the donor fork localized by the E2 raw55 inverse conflict.
    east,west,recipient=[o['full'][s] for s in ('E1','W1','E2')]
    assert east[37:50]==west[37:50]
    forkmap=dict(zip(east[37:50],recipient[42:55]))
    assert len(set(forkmap.values()))==len(forkmap)
    fork=dict(training='E1=W1 raw[37,50) to E2 raw[42,55)',frozen_map=forkmap,
              donor_eyes=[east[50],west[50]],recipient_eye=recipient[55])
    assert west[50] in forkmap and forkmap[west[50]]==recipient[55]
    assert east[50] not in forkmap and recipient[55] in forkmap.values()
    return dict(results=results,fork=fork,frame='raw header-inclusive start/source; error lists are offsets from start; frozen 16 cells',
                oracle='seed 1871, 100 exhaustive five-letter fixtures',hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (source,prior,Path(__file__))})

if __name__=='__main__':print(json.dumps(main()))

