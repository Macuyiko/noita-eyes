import weak_allow_model as A,packet_time_model as B
from column_orbit import *
V=Path(__file__)
def read(name):return json.loads(V.with_name(name+'.json').read_bytes())['results']
def recover(r,skip):
    F=B if skip else A
    a,p,H=r['key']
    baseev=r['events'] if skip else [['W1',t] for t in r['events']]
    F.ends=B.ends.copy()
    F.eq=[(u,v) for u,v,d in fixed]+[(('E1',i),('W1',i)) for i in [*range(29,33),*range(37,50)]]
    for i,g in cells.items():
        w=[x for j,x in enumerate(g) if (i,j)!=skip]
        F.eq.extend((w[0],x) for x in w[1:])
    rows={k:row[:] for k,row in D.items()};ev=baseev.copy();inputs={}
    for k in ['W1','E2','E1','W2','W3','E3','E4','W4','E5']:
        b=a[:]
        for i in range(F.ends[k]):
            if k in ('W1','E2'):h=b.index(D[k][i])
            else:
                h=inputs['W1',i] if k=='E1' and (29<=i<33 or 37<=i<50) else H[1+(i+len(ev))%(len(H)-1)]
                if (k,i) in [('E1',34),('W2',9),('W3',6),('E3',7),('E4',7),('W4',7),('E5',7),('E3',17)]:h=0
                rows[k][i]=b[h]
                if not h:ev.append([k,i])
            inputs[k,i]=h
            b=b[1:]+b[:1] if h else [b[p.index(j)] for j in range(83)]
    F.D=rows;F.src[0]={'key':r['key'],'job':[0,ev]}
    locked={rows[k][i] for k,i in ev if i==min(t for l,t in ev if l==k)}
    s,ask=F.build(0,set(range(83))-locked)
    assert ask({},True,cap=10000)['status']=='True'
    s.delete()
    return dict(skip=skip,plant=sha(json.dumps(rows).encode()),key=r['sha'])
if __name__=='__main__':
    plants=[recover(r,(r['omit'],r['j'])) for r in read('weak_cell') if 'key'in r]+[recover(r,None) for r in read('weak_allow') if 'key'in r]
    support={'W1':set(),'E2':set()};n=0
    for r in read('weak_dual'):
        if 'key' not in r['base']:continue
        for k,t in [('W1',99),('E2',112)]:
            for c,q in enumerate(r[k]):
                if 'key' not in q:assert q['status']=='False';continue
                a,p,H=q['key'];M={};tr=[]
                assert sha(json.dumps(q['key']).encode())==q['sha']
                assert sorted(a)==sorted(p)==list(range(83)) and len(H)<=37 and 0 in H and all((p[0] if not h else h-1) not in H for h in H)
                for l in ['W1','E2']:
                    b=a.copy()
                    for i,x in enumerate(D[l]):
                        if (l,i) in [('W1',99),('E2',112)]:
                            if k!=l:b=b[1:]+b[:1];continue
                            x=c
                        h=M[l,i]=b.index(x)
                        assert h in H
                        if not h:tr.append((l,i))
                        b=b[1:]+b[:1] if h else [b[p.index(j)] for j in range(83)]
                assert tr==[('W1',i) for i in r['events']]
                assert all(M[u]==M[v] for u,v,d in fixed) and all(len({M[x] for x in g})==1 for g in cells.values())
                n+=1;support[k].add(c)
    out={k:sorted(set(range(83))-v) for k,v in support.items()}
    print(len(plants),n,out)
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (V,C,A.P,B.P,*[V.with_name('weak_'+name+'.json') for name in ['cell','dual','allow','early','extend']])},coordinates='raw header-inclusive zero-based. Physical replay and synthetic recovery checks only.',plants=plants,verified=n,excluded=out))+'\n')
