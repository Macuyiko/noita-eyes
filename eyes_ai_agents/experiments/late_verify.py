from column_orbit import *
V=Path(__file__)
def audit(x,both):
    start,events,cap,stop,seed=x['job']
    deck,move,hh=x['key']
    assert sha(json.dumps(x['key']).encode())==x['sha']
    assert sorted(deck)==sorted(move)==list(range(83))
    assert len(set(hh))==len(hh)<=37 and all((move[i] if not i else i-1) not in hh for i in hh)
    M={};trig=[];hits={};eligible={}
    for k,row in D.items():
        rank=[deck.index(i) for i in range(83)]
        H=set(hh)
        until=len(row) if k in ('W1','E2') else 50 if k=='E1' else 25 if both else start
        hits[k]=eligible[k]=len(row)
        for i in range(start,len(row)):
            a=M[k,i]=rank[row[i]]
            if i<until:
                assert a in hh
                if a==0:trig.append([k,i])
            elif a not in hh:
                hits[k]=min(hits[k],i)
                H.add(a)
                if len(H)>37 or any((move[j] if j==0 else j-1) in H for j in H):eligible[k]=min(eligible[k],i)
            rank=[move[j] if a==0 else (j-1)%83 for j in rank]
    assert sorted(events)==sorted(trig)
    assert all(M[u]==M[v] for u,v,d in fixed)
    assert all(len({M[u] for u in g})==1 for g in cells.values())
    assert all(M['E1',i]==M['W1',i] for i in [*range(29,33),*range(37,50)])
    return dict(job=x['job'],width=len(hh),key=x['key'],sha=x['sha'],first_invalid_or_end=hits,expanding_heads_individually=eligible)
if __name__=='__main__':
    files=[V.with_name('late_'+n+'.json') for n in ('stutter','stutter_retry','both','both_more')]
    rec=[]
    for i,f in enumerate(files):
        r=json.loads(f.read_bytes())['results']
        print(f.name,Counter(x['status'] for x in r))
        for x in r:
            if 'key' not in x:continue
            y=audit(x,i>=2);rec.append(y)
            if i>=2:print(y['job'][1][-2:],y['width'],y['first_invalid_or_end'],y['expanding_heads_individually'])
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (C,V,*files,V.with_name('column_orbit.py'),V.with_name('fresh_clock.py'))},coordinates='zero-based raw, header inclusive. W1 and E2 [start,end), E1 [start,50), other panels [0,25) only for both runs. Key root, old-to-new special permutation, readable slots.',results=rec))+'\n')

