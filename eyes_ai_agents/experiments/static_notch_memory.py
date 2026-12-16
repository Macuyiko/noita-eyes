"""Fixed output meanings and a finite suffix of ciphertext as selector state."""
from collections import Counter,defaultdict,deque
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from static_notch_clock import CORPUS,ties,classes

def evaluate(data,labels,h,clock):
    lookup=defaultdict(list)
    for k,row in data.items():
        for t in range(1,len(row)):
            context=tuple(row[max(0,t-h):t])
            lookup[context,t if clock else None,labels[row[t]]].append((k,t,row[t]))
    conflicts=[(a,b) for group in lookup.values() for a,b in combinations(group,2) if a[2]!=b[2]]
    return conflicts,len(lookup)

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    adj=defaultdict(list);edges=[]
    for name,pairs in ties(data).items():
        for a,b in pairs:
            x,y=[data[k][t] for k,t in (a,b)]
            adj[x].append((y,name,a,b));adj[y].append((x,name,a,b));edges.append((x,y))
    labels=classes(edges)
    rows=[]
    for h in range(16):
        row={}
        for clock in (False,True):
            bad,entries=evaluate(data,labels,h,clock)
            row[str(clock)]=dict(conflicts=len(bad),entries=entries,first=bad[:1])
            # Independent pairwise suffix check: compare each output-pair with
            # equal decoded class; raw0 is the first available history symbol.
            expected=0
            buckets=defaultdict(list)
            for k,raw in data.items():
                for t in range(1,len(raw)):buckets[labels[raw[t]]].append((raw,t))
            for v in buckets.values():
                for (u,t),(w,j) in combinations(v,2):
                    if u[t]==w[j] or (clock and t!=j) or min(t,h)!=min(j,h):continue
                    expected+=all(u[t-i]==w[j-i] for i in range(1,min(t,h)+1))
            assert expected==len(bad)
        rows.append(row)
    q=deque([(72,[])]);seen={72}
    while q:
        x,path=q.popleft()
        if x==44:break
        for y,n,a,b in adj[x]:
            if y not in seen:seen.add(y);q.append((y,path+[(x,y,n,a,b)]))
    assert x==44
    assert data['E1'][37:50]==data['W1'][37:50] and data['E1'][36]!=data['W1'][36]
    assert rows[13]['True']['conflicts']==1 and rows[14]['False']['conflicts']==0
    # Positive and negative lookup controls, with identical most recent symbols.
    fixture={'A':[0,1,2,3],'B':[5,1,2,4]}
    lab=list(range(83));lab[4]=3
    assert len(evaluate(fixture,lab,2,False)[0])==1
    assert not evaluate(fixture,lab,3,False)[0]
    p=Path(__file__)
    p.with_suffix('.json').write_text(json.dumps(dict(results=rows,certificate=path,coordinates='raw zero-based header-inclusive; history includes raw0, output begins at raw1',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in (p,CORPUS,p.with_name('static_notch_clock.py'),p.with_name('paperclip_hidden_predecessor.py'))}),indent=1))
    print(path)
    print([(h,r['False']['conflicts'],r['True']['conflicts']) for h,r in enumerate(rows)])
if __name__=='__main__':main()
