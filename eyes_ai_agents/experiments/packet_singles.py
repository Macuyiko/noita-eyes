from packet_min import *
V=Path(__file__);K=V.with_name('packet_domains.json')
A=V.with_name('late_verify.json')
ps=sorted(set(tuple(x[1:]) for x in data['survivors']))
rows=json.loads(K.read_bytes())['results']
def check(key,indices):
    root,p,H=key
    assert sorted(root)==sorted(p)==list(range(83))
    assert len(H)<=37 and 0 in H and p[0] not in H and all(not i or i-1 not in H for i in H)
    M={}
    for k,end in data['ends'].items():
        deck=root.copy()
        for t,c in enumerate(D[k][:end]):
            a=M[k,t]=deck.index(c)
            assert a in H and (a==0)==(t in data['triggers'][k])
            deck=[deck[p.index(i)] for i in range(83)] if not a else deck[1:]+deck[:1]
    assert all(M[fixed[i][0]]==M[fixed[i][1]] for i in indices)
    return [M['E2',t] for t in (49,50,84,85)]
w=[]
for i in range(len(fixed)):
    j=next(j for j,x in enumerate(rows) if x['possible']>>i&1)
    r=solve(ps[j],[i])
    r.update(i=i,j=j,heads=check(r['key'],[i]))
    w.append(r)
print('single checks',len(w))
print('unrestricted controls',[check(x['key'],range(47)) for x in json.loads(A.read_bytes())['results'][-3:]])
for i in [4,5]:print(i,w[i]['heads'])
V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (J,K,A,V,C,V.with_name('packet_min.py'))},coordinates='same raw zero-based positions as packet_zero.json',fixed=fixed,results=w))+'\n')
