from swap_wire_verify import replay
from swap_wire_core_proof import core
from swap_wire import src,data,edges,windows
from pathlib import Path
from hashlib import sha256
import json
p=Path(__file__)
def main():
    names=['class','probes','high','three','core','joint','verify','core_proof','last']
    files=[p,src]
    obj={}
    for name in names:
        f=p.with_name('swap_wire_'+name+'.json')
        files.append(f)
        obj[name]=json.loads(f.read_bytes())
        for n,h in obj[name]['hashes'].items():
            assert sha256((src if n=='corpus.json' else p.with_name(n)).read_bytes()).hexdigest()==h
    assert len(obj['verify']['tests'])==68 and len(obj['core_proof']['results'])==41
    assert all('verified' in r for r in obj['verify']['tests']+obj['core_proof']['results'])
    assert len(core(False))==123
    d8=next(r for r in obj['joint']['results'] if r['d']==8 and r['total']==103)
    base=[a for a in core(False) if a[0][0]!='E4' or a in edges(True)]
    def test(d,key):
        h=replay(d,key)
        assert all(h[a]==h[b] for a,b in base)
        return h
    h=test(8,d8['res'])
    rows=obj['last']['results']
    assert [r['d'] for r in rows]==[1,2,4,8]
    calls=[]
    for r in rows:
        solutions=[test(r['d'],key) for key in r['keys']]
        for t,pair in zip(r['status'],r['optional']):
            if isinstance(t,int):
                a,b=map(tuple,pair)
                assert solutions[t][a]==solutions[t][b]
    for j,pair in enumerate(rows[0]['optional']):
        if all(r['status'][j]=='no' for r in rows):calls.append(pair)
    print(calls)
    out=dict(verified=109,common_rejections=calls,coordinates='raw zero-based header-inclusive common raw0',base=base,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in files})
    p.with_suffix('.json').write_text(json.dumps(out,indent=1))
if __name__=='__main__':main()
