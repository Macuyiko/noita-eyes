from column_orbit import *
V=Path(__file__)
def test(x,retime):
    a,p,H=x['key']
    assert sha(json.dumps([a,p,H]).encode())==x['sha']
    assert sorted(a)==sorted(p)==list(range(83))
    assert 0 in H and len(H)<=37 and all((p[0] if not h else h-1) not in H for h in H)
    M={};tr=[];fail={};moved=sum(j!=(i-1)%83 for i,j in enumerate(p))
    for k,row in D.items():
        end=len(row) if k in ('W1','E2') else (50 if k=='E1' else 25) if retime else 0
        deck=a.copy()
        for i,c in enumerate(row):
            h=deck.index(c)
            if h not in H:break
            M[k,i]=h
            if h==0 and i<end:tr.append([k,i])
            deck=deck[1:]+deck[:1] if h else [deck[p.index(z)] for z in range(83)]
        else:i=len(row)
        assert i>=end
        if end<len(row):fail[k]=i
    assert sorted(tr)==sorted(x['events'])
    assert all(M[u]==M[v] for u,v,d in fixed)
    assert all(len({M[z] for z in g})==1 for g in cells.values())
    if retime:assert all(M['W1',i]==M['E1',i] for i in [*range(29,33),*range(37,50)])
    return dict(sha=x['sha'],events=x['events'],fail=fail,moved=moved,width=len(H))
if __name__=='__main__':
    out={};files=[V,C,V.with_name('column_orbit.py'),V.with_name('fresh_clock.py')]
    for name in ['packet_retime','packet_times']:
        f=V.with_name(name+'.json');files.append(f)
        src=json.loads(f.read_bytes())['results']
        rows=out[name]=[test(x,name=='packet_retime') for x in src if 'key' in x]
        print(name,len(rows),'max', {k:max(r['fail'][k] for r in rows) for k in rows[0]['fail']})
        if name=='packet_times':
            for key,sel in [('early',lambda k,i:i<28),('W1',lambda k,i:k=='W1' and i>=59),('E2',lambda k,i:k=='E2' and i>=60)]:
                print(key,Counter((k,i) for r in rows for k,i in r['events'] if sel(k,i)))
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in files},coordinates='raw zero-based header inclusive, first invalid index or end',results=out))+'\n')
