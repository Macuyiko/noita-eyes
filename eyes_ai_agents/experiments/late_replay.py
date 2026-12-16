from column_orbit import *
V=Path(__file__)
def replay(x):
    start,events,cap,stop,mode=x['job']
    deck,move,hh=x['key']
    assert sha(json.dumps(x['key']).encode())==x['sha']
    if isinstance(mode,str) and mode.startswith('rename'):
        m=random.Random(int(mode[6:] or 2176)).sample(range(83),83)
        deck=[m.index(t) for t in deck]
    assert sorted(deck)==sorted(move)==list(range(83))
    assert len(set(hh))==len(hh)<=37 and all((move[i] if not i else i-1) not in hh for i in hh)
    M={};trig=[];hits={};eligible={};late={}
    for k,row in D.items():
        rank=[deck.index(i) for i in range(83)]
        H=set(hh)
        until=len(row) if k in ('W1','E2') else stop
        hits[k]=eligible[k]=len(row)
        counts=[]
        for i in range(start,len(row)):
            a=M[k,i]=rank[row[i]]
            if i<until:
                assert a in hh
                if a==0:trig.append([k,i])
            else:
                counts.append(int(a in hh))
                if a not in hh:
                    hits[k]=min(hits[k],i)
                    H.add(a)
                    if len(H)>37 or any((move[j] if j==0 else j-1) in H for j in H):eligible[k]=min(eligible[k],i)
            rank=[move[j] if a==0 else (j-1)%83 for j in rank]
        if counts:late[k]=[sum(counts),len(counts)]
    if isinstance(mode,str):events=events+[[k,t] for k,ts in x['extra'].items() for t in ts]
    assert sorted(events)==sorted(trig)
    assert all(M[u]==M[v] for u,v,d in fixed)
    assert all(len({M[u] for u in g})==1 for g in cells.values())
    key=[deck,move,hh]
    return dict(stop=stop,events=trig,width=len(hh),key=key,sha=sha(json.dumps(key).encode()),first_invalid_or_end=hits,expanding_heads_individually=eligible,late=late)
if __name__=='__main__':
    files=[V.with_name('late_'+n+'.json') for n in ('extend','warm','fixed','split')]
    rec=[]
    for f in files:
        r=json.loads(f.read_bytes())['results']
        print(f.name,Counter(x['status'] for x in r if x['job'][-1]!='plant'))
        for x in r:
            if x['job'][-1]=='plant' or 'key' not in x:continue
            y=replay(x);rec.append(y)
            if y['stop']==25:print(y['events'],y['width'],y['first_invalid_or_end'],y['expanding_heads_individually'],sum(a for a,b in y['late'].values()))
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (C,V,*files,V.with_name('column_orbit.py'),V.with_name('fresh_clock.py'))},coordinates='zero-based raw, header inclusive. W1 and E2 [0,end), others [0,stop). Each key root, old-to-new special permutation and readable slots.',results=rec))+'\n')
