"""Independent direct simulation of position permutations, without event compression."""
from phrase_fold import C,D,Path,json,random,hashlib
from collections import defaultdict
P=Path(__file__)
S=P.with_name('phrase_paircut.json')
survive=json.loads(S.read_text())['survive']
def inputs(field):
    p=list(range(42,65))
    return field+list(range(37,42))+p+field+[65,66,67]+p+field+list(range(68,80))
W={'W1':inputs(list(range(24,28))),'E2':inputs(list(range(28,37)))}
def direct(m,s,l,r,rows):
    edges=defaultdict(list)
    for k,w in W.items():
        state=list(range(83))
        assert len(w)==len(rows[k])
        for h,c in zip(w,rows[k]):
            inv=[0]*83
            for i,j in enumerate(state):inv[j]=i
            edges[h].append((83+c,state));edges[83+c].append((h,inv))
            if m>>(h-24)&1:state=state[l:l+r]+state[:l]+state[l+r:]
            state=state[-s:]+state[:-s]
    done=set()
    for v in edges:
        if v in done:continue
        for x in range(83):
            values={v:x};q=[v];ok=True
            while q and ok:
                i=q.pop()
                for j,p in edges[i]:
                    y=p[values[i]]
                    if j not in values:values[j]=y;q.append(j)
                    elif values[j]!=y:ok=False;break
            if ok:done.update(values);break
        else:return False
    return True
rng=random.Random(22181)
results=[]
for key in rng.sample(list(survive),256):
    m=int(key);_,a,b=map(int,rng.choice(survive[key]).split(','))
    s=rng.randrange(1,83)
    x,y=sorted((s*a%83,s*b%83))
    l,r=83-y,x
    heads=rng.choices(range(83),k=80)
    locations=rng.sample(range(83),83)
    plant={}
    for k,w in W.items():
        slots=locations[:];plant[k]=[]
        for h in w:
            plant[k].append(slots.index(heads[h]))
            if m>>(h-24)&1:slots=[z+r if z<l else z-l if z<l+r else z for z in slots]
            slots=[(z+s)%83 for z in slots]
    assert direct(m,s,l,r,plant)
    results.append([m,s,l,r,direct(m,s,l,r,{k:D[k][25:]for k in W})])
print(len(results),sum(x[-1] for x in results))
P.with_suffix('.json').write_text(json.dumps(dict(sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in (C,P,S,P.with_name('phrase_fold.py'))},raw='[25,end) zero based',results=results)))
