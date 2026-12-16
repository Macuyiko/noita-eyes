from phrase_fold import *
import subprocess,collections
P=Path(__file__)
S=P.with_name('phrase_sparse.json')
M=json.loads(S.read_text())['guard_filter']
W=words()
def act(m,h):return 0 if h<24 else m>>(h-24)&1
def graph(m,rows):
    # z for card c after specified events, with elapsed time subtracted.
    adj=collections.defaultdict(list);edges=set()
    for k,w in W.items():
        events=[]
        for t,(h,c) in enumerate(zip(w,rows[k])):
            v=(c,())
            for j in range(len(events)):
                u=(c,tuple(events[:j+1]));edges.add((v,u));v=u
            adj[v].append((h,t));adj[h].append((v,-t))
            if act(m,h):events.append(t)
    pos={};n=0
    for v in adj:
        if v in pos:continue
        pos[v]=(n,0);stack=[v]
        while stack:
            x=stack.pop()
            for y,d in adj[x]:
                a=(n,(pos[x][1]+d)%83)
                if y in pos:
                    if pos[y]!=a:return None
                else:pos[y]=a;stack.append(y)
        n+=1
    def get(x):
        nonlocal n
        if x not in pos:pos[x]=(n,0);n+=1
        return pos[x]
    E=set()
    for x,y in sorted(edges):
        i,p=get(x);j,q=get(y)
        E.add((i,j,(p-q)%83))
    return n,sorted(E)
def dump(m,rows,pair=(0,0,0)):
    g=graph(m,rows)
    if g is None:return '-1 0 0 0 0'
    n,e=g
    return f'{n} {len(e)} {pair[1]} {pair[2]} {pair[0]}\n'+'\n'.join(' '.join(map(str,x))for x in e)
R={k:D[k][1:]for k in W}
if __name__=='__main__':
    def batch(cases):
        out=subprocess.check_output([P.parents[1]/'tmp/phrase_offset.exe'],input=(str(len(cases))+'\n'+'\n'.join(cases)+'\n').encode()).decode().splitlines()
        assert len(out)==len(cases)
        return [x.split()for x in out]
    rng=random.Random(2218)
    cases=[];pairs=[]
    for m in M+M:
        a,b=sorted(rng.sample(range(1,83),2))
        shift=0 if len(cases)<len(M) else rng.randrange(1,83)
        triple=sorted([shift,(a+shift)%83,(b+shift)%83])
        state0=rng.sample(range(83),83);heads=[rng.randrange(83)for _ in range(87)]
        rows={}
        for k,w in W.items():
            state=state0[:];rows[k]=[]
            for h in w:
                rows[k].append(state[heads[h]])
                if act(m,h):
                    state=state[83-b:83-b+a]+state[:83-b]+state[83-b+a:]
                    state=state[-shift:]+state[:-shift]
                state=state[-1:]+state[:-1]
        cases.append(dump(m,rows,triple));pairs.append([','.join(map(str,triple))])
    assert batch(cases)==pairs
    sol=batch([dump(m,R,(-1,0,0)) for m in M])
    print('guarded triples',sum(map(len,sol)),flush=True)
    U=json.loads(S.read_text())['full_raw1_prefix_ordinary']
    extra=[]
    for start in range(0,len(U),512):
        extra.extend(batch([dump(m,R)for m in U[start:start+512]]))
        if start%4096==0:print(start,sum(map(len,extra)),flush=True)
    print('unguarded packets',sum(map(len,extra)),flush=True)
    digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    P.with_suffix('.json').write_text(json.dumps(dict(sha256={p.name:digest(p)for p in (C,S,P,P.with_suffix('.cpp'),P.with_name('phrase_fold.py'))},raw='zero based [1,end) W1 E2 E1',planted=pairs,masks=M,survive=sol,unguarded=extra)))
