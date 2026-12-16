from phrase_fold import *
import subprocess,collections
P=Path(__file__)
S=P.with_name('phrase_paircut.json')
W={k:w[24:] for k,w in words(None).items()}
def act(m,h):return m>>(h-24)&1
def case(m,rows,pairs):
    # z=slot - s*time. Reuse each card's z until an exceptional move.
    arcs=collections.defaultdict(list);events=set()
    for k,w in W.items():
        past=()
        for t,(h,c) in enumerate(zip(w,rows[k])):
            x=(c,())
            for j,u in enumerate(past):
                y=(c,past[:j+1]);events.add((x,y,u));x=y
            arcs[x].append((h,t));arcs[h].append((x,-t))
            if act(m,h):past+=(t,)
    groups={};n=0
    for v in list(arcs)+sorted({x for a,b,t in events for x in (a,b)}):
        if v in groups:continue
        groups[v]=(n,0);stack=[v]
        while stack:
            a=stack.pop()
            for b,d in arcs[a]:
                val=(n,(groups[a][1]+d)%83)
                if b in groups:assert groups[b]==val
                else:groups[b]=val;stack.append(b)
        n+=1
    E=[]
    for a,b,t in sorted(events):
        i,p=groups[a];j,q=groups[b]
        E.append(f'{i} {j} {(p+t)%83} {(q+t)%83}')
    return '\n'.join([f'{n} {len(E)} {len(pairs)}']+E+[' '.join(pair.split(',')[1:]) for pair in pairs])
def batch(cases):
    out=subprocess.check_output([P.parents[1]/'tmp/phrase_exactcut.exe'],input=(str(len(cases))+'\n'+'\n'.join(cases)+'\n').encode()).decode().splitlines()
    assert len(out)==len(cases)
    return [x.split()for x in out]
rng=random.Random(2220)
cases=[];keys=[]
for _ in range(128):
    m=sum(1<<j for j in rng.sample(range(56),3))
    s=rng.randrange(1,83)
    a,b=sorted(rng.sample(range(1,83),2))
    u,v=sorted([s*a%83,s*b%83])
    l,r=83-v,u
    state0=rng.sample(range(83),83);heads=[rng.randrange(83)for _ in range(80)]
    rows={}
    for k,w in W.items():
        state=state0[:];rows[k]=[]
        for h in w:
            rows[k].append(state[heads[h]])
            if act(m,h):state=state[l:l+r]+state[:l]+state[l+r:]
            state=state[-s:]+state[:-s]
    cases.append(case(m,rows,[f'0,{a},{b}']));keys.append(f'{s},{l},{r}')
assert all(k in o for k,o in zip(keys,batch(cases)))
print('controls pass',flush=True)
if S.exists():
    R={k:D[k][25:]for k in W}
    data=list(json.loads(S.read_text())['survive'].items())
    results={};count=0
    for start in range(0,len(data),256):
        block=data[start:start+256]
        out=batch([case(int(m),R,p) for m,p in block])
        for (m,p),res in zip(block,out):
            count+=len(p)*82+len({x for pair in p for x in pair.split(',')[1:]})
            if res:results[m]=res
        if start%4096==0:print(start,count,len(results),flush=True)
    print(count,len(results),sum(map(len,results.values())))
    digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    P.with_suffix('.json').write_text(json.dumps(dict(sha256={p.name:digest(p)for p in (C,P,S,P.with_suffix('.cpp'),P.with_name('phrase_fold.py'))},raw='zero based [25,end) W1 E2',planted=keys,total=count,survive=results)))
