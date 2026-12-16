import random
from branch_phase import *
f=Path(__file__)
def audit(key,start):
    K=key['K'];u=list(range(83));assert sorted(key['deck'])==u
    if start:
        assert K==37
        fallback=[(i-K)%83 for i in u]
        def move(a,h):return key['moves'].get(f'{a},{h}',fallback)
    else:
        assert K==83 and key['trigger']==[45,76]
        def move(a,h):
            row=key['special'] if [a,h]==key['trigger'] else key['rows'][h]
            return [row.index(i)for i in u]
    M={(a,h):move(a,h) for a in range(-1,K)for h in range(K)}
    for p in M.values():
        assert sorted(p)==u
        if start:assert all(p[h]>=K and p[h+K]==h for h in range(K))
    def decrypt(ct):
        state=[key['deck'].index(c)for c in u];last=-1;inputs=[]
        for c in ct:
            h=state[c];assert h<K
            state=[M[last,h][i]for i in state]
            inputs.append(h);last=h
        return inputs
    def encrypt(inputs,deck):
        last=-1;states=[];ct=[]
        for h in inputs:
            states.append(deck);ct.append(deck[h]);nextdeck=[None]*83
            for i,j in enumerate(M[last,h]):nextdeck[j]=deck[i]
            last=h;deck=nextdeck
        return ct,states
    tp={};states={};hits=[];contexts=Counter()
    rng=random.Random(2231);rename=u[:];rng.shuffle(rename)
    for name,row in D.items():
        ct=row[start:];pt=decrypt(ct)
        check,tr=encrypt(pt,key['deck']);assert ct==check
        assert encrypt(pt,[rename[c]for c in key['deck']])[0]==[rename[c]for c in ct]
        tp[name]=[None]*start+pt
        for j,s in enumerate(tr,start):
            states[name,j]=s
            pair=(tp[name][j-1] if j>start else -1,tp[name][j])
            contexts[pair]+=1
            if not start and pair==(45,76):hits.append((name,j))
    if not start:assert hits==[('W1',33),('E2',38)]
    else:assert set(key['moves'])=={f'{a},{h}'for a,h in contexts}
    for _ in range(32):
        for row in D.values():
            pt=[rng.randrange(K)for _ in row[start:]]
            ct,_=encrypt(pt,key['deck']);assert decrypt(ct)==pt
            if start:assert all(x!=y for x,y in zip(ct,ct[1:]))
    rel={}
    for n,(a,i,b,j,l) in windows.items():
        assert tp[a][i:i+l]==tp[b][j:j+l]
        def chart(t):
            x=states[a,i+t];y=states[b,j+t]
            return [y[x.index(c)]for c in u]
        rel[n]=chart(1)
        assert all(chart(t)==rel[n] for t in range(1,l+1))
    G,S,T,F=[rel[n]for n in ('H5','W1S','H1','H6')]
    assert all(T[G[c]]==F[S[c]]for c in u)
    assert (G[25],F[23],T[61])==(3,77,77) and S[25]!=23
    pairs=[tp[a][i-1:i+1]for a,i in [('W1',33),('E2',38),('W1',63),('W1',93),('E2',73)]]
    x,y=pairs[0],pairs[2]
    assert pairs==[x,x,y,y,y] and x[1]==y[1] and M[tuple(x)]!=M[tuple(y)]
    return dict(start=start,slots=len(set(sum(tp.values(),[]))-{None}),cells=sum(contexts.values()),moves=len({tuple(M[p])for p in contexts}),pairs=pairs,hits=hits,ties=sum(w[-1]for w in windows.values()),singleton_contexts=sum(v==1 for v in contexts.values()),generated_corpora=32)
if __name__=='__main__':
    files=['lag_pair.py','lag_pair_fit.py','lag_pair_fit.json','lag_one.py','lag_one.json','rotation_common_compare.json','branch_phase.py','branch_min.py',f.name]
    res=dict(coordinates='raw zero-based header inclusive half-open, process [start,end)',sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in [C]+[f.with_name(x)for x in files]})
    for i,name in enumerate(['lag_one','lag_pair_fit']):
        res[name]=audit(json.loads(f.with_name(name+'.json').read_bytes()),i);print(res[name])
    f.with_suffix('.json').write_text(json.dumps(res,indent=2))
