import header_suffix as s
import header_deep as d
from header_suffix import Path,hashlib,json,C,ProcessPoolExecutor
P=Path(__file__)
def audit(job):
    j,r=job
    old=s.trial
    def trial(rows,g,H,pin=None):
        if not pin:return {'status':'skip','stats':{'conflicts':0},'size':0}
        deck,f=pin
        x=old(rows,g,H,pin)
        assert x['key_hash']==r['plant']
        s.Cadical195=d.OneShot
        y=old(rows,g,H,pin)
        assert x['key'][0]==y['key'][0]==deck
        diff=[i for i in range(83) if x['key'][1][i]!=y['key'][1][i]]
        assert all(not H>>i&1 for i in diff)
        assert all(x['key'][1][i]==y['key'][1][i]==f[i] for i in range(83) if H>>i&1)
        result.update(different_unused=diff,plant=hashlib.sha256(bytes(deck+f+list(s.expand(*g)[0])+list(s.expand(*g)[1])+[i for i in range(83) if H>>i&1])).hexdigest())
        return x
    result=dict(j=j)
    original=s.Cadical195
    s.trial=trial
    try:s.run((j,r['job']))
    finally:s.trial=old;s.Cadical195=original
    return result
if __name__=='__main__':
    source=s.P.with_suffix('.json')
    old=json.loads(source.read_bytes())['records']
    jobs=[(i,r) for i,r in enumerate(old) if r['actual']['status']=='None']
    with ProcessPoolExecutor(3) as pool:
        out=list(pool.map(audit,jobs))
    print([len(x['different_unused']) for x in out])
    path=d.P.with_suffix('.json')
    deep=json.loads(path.read_bytes())['records']
    assert all(v['plant']==w['plant'] and v['job']==old[w['j']]['job'] for v,w in zip(deep,out,strict=True))
    assert all(r['actual']['status']=='False' for r in deep)
    assert all(r['actual']['status']=='False' for r in old if r['actual']['status']!='None')
    P.with_suffix('.json').write_text(json.dumps(dict(records=out,frame='planted controls at exposed raw0 lengths',hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in [C,P,source,s.P,d.P,path]})))
