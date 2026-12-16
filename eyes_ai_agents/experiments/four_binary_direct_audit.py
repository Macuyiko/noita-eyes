from four_binary_feed import *
from collections import Counter
P=Path(__file__)
def digest(v):return sha256(json.dumps(v,sort_keys=True).encode()).hexdigest()
def replay(x,end):
    root=x['deck']
    p=x['perm']
    assert sorted(root)==sorted(p)==list(range(83))
    used=H.copy()
    extra=[]
    for k in ('W1','E2','E1'):
        rank={c:i for i,c in enumerate(root)}
        for t in range(25,len(data[k])):
            h=rank[data[k][t]]
            if k!='E1':assert h==heads[k,t]
            else:
                test=used|{h}
                if p.index(0) in test or any(i-1 in test for i in test if i):
                    assert t>=end
                    assert x['fail']==[t,data[k][t],h]
                    break
                extra.append(h);used=test
            rank={c:(a-1)%83 if h else p.index(a) for c,a in rank.items()}
    assert x['inputs']==extra[:end-25] and len(used)<=37
    return dict(case=x['case'],key=digest([root,p]),reads=extra,fail=x.get('fail'))
def main():
    files=[P,src,keyfile,P.with_name('four_binary_feed.py')]
    records={}
    for name in ['fast','early','free','deep','long','next']:
        path=P.with_name('four_binary_'+name+'.json')
        files.append(path)
        doc=json.loads(path.read_text())
        for fn,hashval in doc['hashes'].items():
            f=src if fn==src.name else P.with_name(fn)
            assert sha256(f.read_bytes()).hexdigest()==hashval
        results=doc['results']
        records[name]=dict(counts=dict(Counter(x['status'] for x in results)),open=[x['case'] for x in results if x['status']=='UNKNOWN'],witnesses=[replay(x,x['case'][0]) for x in results if x['status']=='SAT'],plants=[x['status'] for x in doc['controls']])
        if name=='free':
            from four_binary_stutter import partial, product, propagate
            r,p=propagate(data,heads)
            assert (r[69],r[40],r[63],p[4])==(0,33,47,0) and 43 in H
            assert set(i for i in range(83) if i not in H and i-1 not in H and (i+1)%83 not in H)=={10,11,39,52,61}
            # 25 ordinary (slot zero holds 69). If 26 ordinary, 27 reads
            # 33-2, so 28 must read 47-3 = 44, adjacent to 43.
            keep=[]
            for bits in product((0,1),repeat=7):
                ev={26}|{t for t,m in zip(range(27,34),bits) if m}
                if partial(data,heads,set(),ev,34):keep.append(sorted(ev))
            assert keep==[x['case'][1] for x in results]
        if name=='deep':
            assert records['free']['open']==[x['case'] for x in results]
            assert not records[name]['open'] and [x['case'][1] for x in results if x['status']=='SAT']==[[26]]
        print(name,records[name] if name in ['deep','next'] else records[name]['counts'])
    P.with_suffix('.json').write_text(json.dumps(dict(records=records,coordinates='raw zero-based header inclusive, common entry 25, exclusive ends',key_hash=digest(v),hashes={f.name:sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
if __name__=='__main__':main()
