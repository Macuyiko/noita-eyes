from fork_insert_pair import fixed,source,data,P as original
import hashlib,json
from pathlib import Path
P=Path(__file__)
def audit(x,full):
    root=x['root'];p=x['perm'];H=set(x['layout']);R=list(range(83))
    assert sorted(root)==sorted(p)==R and len(H)==37
    inverse=[p.index(i) for i in R]
    bad=[(a,b) for a in H for b in H if (inverse[a] if a==0 else (a-1)%83)==b]
    assert bad==[(x['bad'],x['bad']-1)]
    a,b=bad[0]
    h={};stop={};count={}
    for k,row in data.items():
        rank=[root.index(i) for i in R]
        for t,c in enumerate(row[1:],1):
            u=rank[c]
            if u not in H:
                stop[k]=[t,c,u];break
            h[k,t]=u
            rank=[inverse[i] if u==0 else (i-1)%83 for i in rank]
        count[k]=sum(1 for l,i in h if l==k)
    assert set(stop)==set(data)-{'E4','W4','E5'}
    assert sum(count[k] for k in ('E4','W4','E5'))==350
    assert all(h[u]==h[v] for u,v in fixed)
    assert all((h[k,i],h[k,i+1])!=(a,b) for k,i in h if (k,i+1) in h)
    assert all(c!=d for row in data.values() for c,d in zip(row,row[1:]))
    assert h['E4',28]==h['E5',109]==a and h['E5',30]==h['E4',109]==b
    diff=[i for i in range(1,len(data['E5'])-1) if (h['E4',i]==0)!=(h['E5',i+1]==0)]
    assert not set(diff)&(set(range(29,70))|set(range(78,109)))
    if full:assert not diff
    assert x['hash']==hashlib.sha256(json.dumps([root,p]).encode()).hexdigest()
    return dict(hash=x['hash'],bad=bad,differences=diff,first_unreadable=stop,reads=count)
def main():
    records=[];files=[P,source,original,original.with_name('fork_insert_fold.py'),original.parent.parent/'data/corpus.json']
    for name in ['pair','sync']:
        f=P.with_name('fork_insert_'+name+'.json');files.append(f)
        doc=json.loads(f.read_text())
        for fn,z in doc['hashes'].items():
            path=files[4] if fn=='corpus.json' else P.with_name(fn)
            assert hashlib.sha256(path.read_bytes()).hexdigest()==z
        out=audit(doc['win'],name=='sync');print(out)
        records.append(out)
    P.with_suffix('.json').write_text(json.dumps(dict(records=records,coordinates='raw zero-based header inclusive. raw1 common reset. E4[i] vs E5[i+1]',hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
if __name__=='__main__':main()
