from late_joint import *
Z=Path(__file__)
def audit(r):
    start=r['start']
    root,move,hh=r['key']
    assert sorted(root)==sorted(move)==list(range(83))
    assert len(hh)<=37 and all((move[i] if i==0 else i-1) not in hh for i in hh)
    prefix={};M={};hits=[]
    for k,row in D.items():
        rank=[root.index(i) for i in range(83)]
        for t in range(start,len(row)):
            x=rank[row[t]]
            if x not in hh:
                prefix[k]=t;break
            M[k,t]=x
            if k in R and x==0:hits.append((k,t))
            rank=[move[h] if x==0 else (h-1)%83 for h in rank]
        else:prefix[k]=len(row)
    assert sorted(hits)==sorted(r['events'])
    assert all(prefix[k]==len(R[k]) for k in R)
    assert all(M[u]==M[v] for u,v in base)
    assert all(len({M[u] for u in g})==1 for g in cells.values())
    r.update(first_invalid_or_end=prefix,inputs={k:[M[k,i] for i in range(start,len(row))] for k,row in R.items()})
    return r
if __name__=='__main__':
    jobs=[(s,(('E2',i),('W1',25),('W1',t)),20000) for s in (0,1) for t in (60,61) for i in (63,67,71)]
    with ProcessPoolExecutor(6) as ex:rec=list(ex.map(trial,jobs))
    for r in rec:
        if 'key' in r:
            audit(r)
            print(r['start'],r['events'],len(r['key'][2]),r['first_invalid_or_end'])
    print(Counter(x['status'] for x in rec))
    Z.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (Q,P,C,Z,Z.with_name('late_common.py'),Z.with_name('late_full.py'),Z.with_name('column_orbit.py'),Z.with_name('fresh_clock.py'))},coordinates='zero-based raw, header inclusive, W1 E2 [start,end), remaining panels tested to first inadmissible position',cap=20000,results=rec))+'\n')
