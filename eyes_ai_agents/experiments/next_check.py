from column_orbit import *
V=Path(__file__)
def read(name):
    file=V.with_name(name+'.json')
    obj=json.loads(file.read_bytes())
    for k,h in obj.get('hashes',{}).items():
        if isinstance(h,str):assert sha((C if k==C.name else V.with_name(k)).read_bytes())==h
    return obj['results']
src=json.loads(V.with_name('late_verify.json').read_bytes())['results'][-3:]
ends={k:len(r) if k in ('W1','E2') else 50 if k=='E1' else 25 for k,r in D.items()}
assert sum(ends.values())==421
def check(idx,r,ext):
    if r['status']!='True':return
    root,p,H=r['key']
    assert sha(json.dumps(r['key']).encode())==r['sha']
    assert sorted(root)==sorted(p)==list(range(83))
    assert 0 in H and len(H)<=37 and all((p[0] if not h else h-1) not in H for h in H)
    seen={};events=[];future={}
    for k,row in D.items():
        deck=root.copy()
        for i,c in enumerate(row[:ends[k]]+([ext[k]] if k in ext else [])):
            a=seen[k,i]=deck.index(c)
            assert a in H
            if a==0:
                if i<ends[k]:events.append([k,i])
                deck=[deck[p.index(j)] for j in range(83)]
            else:deck=deck[1:]+deck[:1]
        if k in ext:future[k]=row[ends[k]+1] in [deck[h] for h in H]
    assert sorted(events)==sorted(src[idx]['job'][1])
    assert all(seen[u]==seen[v] for u,v,_ in fixed)
    assert all(len({seen[u] for u in g})==1 for g in cells.values())
    assert all(seen['E1',i]==seen['W1',i] for i in [*range(29,33),*range(37,50)])
    return future
for idx,row in enumerate(read('next_pair')):
    for c,r in enumerate(row['cases']):check(idx,r,dict(W3=c,E4=c))
    for k,r in zip(['W3','E4'],row['single']):check(idx,r,{k:18})
for r in read('next_free'):check(r['idx'],r,dict(W3=18,E4=18))
sets=[]
for idx,row in enumerate(read('next_all')):
    sets.append({c for c,r in enumerate(row) if check(idx,r,dict(W3=c,E4=c))})
print('common excluded',set(range(83))-set.union(*sets))
if V.with_name('next_seven.json').exists():
    for idx,row in enumerate(read('next_seven')):
        print(idx,Counter(r['status'] for r in row[1:]),row[0]['status'])
        for i,r in enumerate(row):
            ext=r['ext']
            if i==0:assert ext=={k:D[k][t] for k,t in ends.items() if t<len(D[k])}
            future=check(idx,r,ext)
            if not i and future:print(len(r['key'][2]),future)
