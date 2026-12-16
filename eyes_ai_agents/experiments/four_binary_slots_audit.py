from four_binary_feed import *
from flip_cuts import setup
from collections import Counter
P=Path(__file__)
def main():
    files=[P,src,keyfile,P.with_name('four_binary_feed.py'),P.with_name('rotation_lower.py')]
    docs=[]
    for suffix in ('','_mask','_second','_split'):
        path=P.with_name('four_binary_slots'+suffix+'.json')
        files.append(path);doc=json.loads(path.read_text())
        for fn,hashval in doc['hashes'].items():
            f=src if fn==src.name else P.with_name(fn)
            assert sha256(f.read_bytes()).hexdigest()==hashval
        docs.append(doc)
    a,b,c,d=docs
    assert sum(a['counts'].values())==3404 and not a['pending']
    assert len(a['keys'])==len(b['records'])==39
    assert not any(x['pending'] or x['actual'] for x in b['records'])
    assert set(range(83))-set(b['union'])=={17,19,26,43,48,49,57,64,72}
    assert not c['unknown'] and len(d['records'])==c['counts']['56_sat']==29
    assert data['E1'][66]==data['W1'][67]==25
    def audit(x,end,ev):
        deck=x['deck'];p=x['perm'];r=list(range(83))
        assert sorted(deck)==sorted(p)==r
        assert sha256(json.dumps([deck,p]).encode()).hexdigest()==x['hash']
        hs={}
        for k,last in [('W1',103),('E2',118),('E1',end)]:
            rank=[deck.index(i) for i in r]
            for t in range(25,last):
                h=rank[data[k][t]];hs[k,t]=h
                assert (h==0)==((k,t) in ev)
                rank=[p.index(i) if h==0 else (i-1)%83 for i in rank]
        h=set(hs.values())
        assert sorted(h)==x['used'] and len(h)<=37 and all((p.index(i) if i==0 else i-1) not in h for i in h)
        assert sum(hs[u]==hs[w] for u,w in setup(data)[0].values() if u in hs)==47
        assert x['changed']==sum(hs[u]!=heads[u] for u in heads)
        assert x['fail']==[end,data['E1'][end],rank[data['E1'][end]]] or end in (51,56)
        return x['hash']
    ev=set(map(tuple,v['events']))|{('E1',30)}
    keys=[audit(x,50,ev) for x in a['keys']]
    for s,x in c['examples'].items():keys.append(audit(x,int(s),ev|({('E1',55)} if s=='56' else set())))
    for x in d['records']:
        assert not x['uncertain'] and not x['wins']
        keys.append(audit(x['witness'],x['deepest'],ev|{('E1',55)}|{('E1',i) for i in x['path']}))
    summary=dict(ends=Counter(x['deepest'] for x in d['records']),key_hashes=keys,coordinates='raw zero-based header inclusive. shared at 25. ends exclusive',hashes={f.name:sha256(f.read_bytes()).hexdigest() for f in files})
    P.with_suffix('.json').write_text(json.dumps(summary,indent=1))
    print(len(keys),summary['ends'])
if __name__=='__main__':main()
