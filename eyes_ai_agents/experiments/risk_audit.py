from risk_minfork import *
V=Path(__file__)
def read(x):return json.loads(V.with_name('risk_'+x+'.json').read_bytes())['results']
def recover(r):
    root,p,H=r['key'];ev=deepcopy(r['events'])
    rows=deepcopy(D);F.ends={l:len(row) if l in ('W1','E2') else 50 if l=='E1' else 25 for l,row in rows.items()}
    for k in ('W2','W3','E3','E4','W4','E5'):
        b=root[:]
        for t in range(25):
            h=0 if (k=='W2' and t==8) or (k not in ('W2','W3') and t==7) else H[1+(t+ord(k[0]))%(len(H)-1)]
            if h==0:ev.append([k,t])
            rows[k][t]=b[h]
            b=b[1:]+b[:1] if h else [b[p.index(j)] for j in range(83)]
    F.D=rows;F.src[0]=dict(job=[None,ev],key=r['key'])
    F.eq=[(u,v) for u,v,d in fixed]+[(g[0],x) for g in cells.values() for x in g[1:]]+[(('E1',i),('W1',i)) for i in [*range(29,33),*range(37,50)]]
    s,ask=F.build(0,set(range(83))-{rows[k][i] for k,i in ev})
    assert ask({},True,cap=20000)['status']=='True'
    s.delete()
    return dict(sha=r['sha'],inputsha=sha(json.dumps(rows).encode()))
if __name__=='__main__':
    split=read('split');rows=read('five')+read('zero')
    assert len(split)==91 and len(rows)==546
    assert {tuple(map(tuple,x['events'])) for x in rows}=={tuple(map(tuple,x['events']))+tuple((k,0 if k==first else t) for k in ['E3','E4','W4','E5']) for x in split if 'key'in x for t in [6,7] for first in [None,'E3','E4','W4','E5'] if first is None or x['events'][-1][1]!=0}
    assert all(x['status'] in ['True','False','collision'] for x in rows+split)
    for x in rows:
        if 'key' not in x:continue
        a,p,H=x['key'];events=x['events']
        assert len(H)<=37 and sorted(a)==sorted(p)==list(range(83)) and 0 in H
        assert sha(json.dumps(x['key']).encode())==x['sha']
        M={};tr=[]
        for k,r in D.items():
            pos=[a.index(c) for c in range(83)]
            for t,c in enumerate(r if k in ('W1','E2') else r[:25]):
                h=M[k,t]=pos[c]
                assert h in H
                if h==0:tr.append([k,t])
                pos=[p[j] if not h else (j-1)%83 for j in pos]
        assert sorted(tr)==sorted(events)
        assert all(M[u]==M[v] for u,v,d in fixed) and all(len({M[x] for x in g})==1 for g in cells.values())
        assert [(h,h-1 if h else p[0]) for h in H if (h-1 if h else p[0]) in H]==[(M['E2',27],M['W1',28])]
    st=read('stutter')
    six=read('six_fit')+read('six_zero')
    target={tuple(map(tuple,x['events']))+(('E1',i),) for x in rows if 'key'in x for i in (25,26,27) if any('key'in y and y['events']==x['events'][:2]+[['E1',i]] for y in st)}
    target.update(tuple(map(tuple,x['events']))+tuple((l,i) for l in ['E3','E4','W4','E5'])+(('E1',0),) for x in split if 'key'in x and x['events'][-1][1]!=0 for i in [6,7])
    assert len(six)==len(target) and {tuple(map(tuple,x['events'])) for x in six}==target
    assert all(x['status'] in ['False','collision'] for x in six)
    ctl=[recover(r) for r in st if 'key'in r]
    print('schedules',len(rows),'replayed',sum('key'in x for x in rows),'six',len(six),'controls',len(ctl))
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (V,C,J,F.P,F.J,V.with_name('risk_minfork.py'),*[V.with_name('risk_'+k+'.json') for k in ['five','zero','split','stutter','six_fit','six_zero']])},coordinates='raw W1 E2 full, six panels [0,25), E1 [0,25) or [0,50) with stutter. Synthetic recovery inputs only in controls.',controls=ctl))+'\n')
