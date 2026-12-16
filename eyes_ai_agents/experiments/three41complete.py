"""Audit the coverage of the full guarded K41 three-position family."""
from pathlib import Path
import hashlib,json
from collections import Counter
from three41 import C,geometries,sizes
P=Path(__file__)
sources={C,P}
def load(name):
    f=P.with_name(name)
    sources.add(f)
    if name.endswith('.jsonl'):return [json.loads(l) for l in f.read_text().splitlines()]
    v=json.loads(f.read_bytes())
    for fname,d in v.get('hashes',{}).items():
        t=C if fname=='corpus.json' else P.with_name(fname)
        assert hashlib.sha256(t.read_bytes()).hexdigest()==d,(name,fname)
        sources.add(t)
    return v
def key(i,g,h):
    return i,*sum(g,[]),h
def main():
    src=load('three41.json')
    load('three41check.json');load('three41audit.json')
    total=sum(sizes(*g,41)[0] for g in geometries(83))
    expected=set()
    for i,co in enumerate(src['cohorts']):
        assert co['totals'][0]==total and co['totals'][2]==len(co['live'])
        for p,q,w,h in co['live']:
            assert h.bit_count()==41
            k=key(i,[p,q,w],h)
            assert k not in expected
            expected.add(k)
    cases={};plants=[]
    for file in ('three41sat.json','three41rest.json'):
        for i,g,hs,vs in load(file)['results']:
            if i<0:
                assert type(vs[0])==list
                plants.append(hashlib.sha256(json.dumps([g,hs,vs]).encode()).hexdigest())
                continue
            for h,v in zip(hs,vs,strict=True):
                k=key(i,g,h)
                assert k not in cases and v in ['False','None']
                cases[k]=v
    assert set(cases)==expected
    first=Counter(k[0] for k,v in cases.items() if v=='None')
    load('three41hard.controls.json')
    records=load('three41hard.jsonl')
    checks=0
    queue={}
    for i,g,h,tag,v,n,*extra in records:
        k=key(i,g,h)
        if tag=='check':
            assert cases[k]==v=='False';checks+=1;continue
        assert cases[k]=='None' and k not in queue and v in ('False','None')
        cases[k]=v;queue[k]=v
    second=Counter(k[0] for k,v in queue.items() if v=='None')
    load('header_deep_audit.json')
    deep=[]
    for r in load('header_suffix.json')['records']+load('header_deep.json')['records']+load('header_rest.jsonl'):
        i,g,h,tag,v,n=r['job']
        k=key(i,g,h)
        if v!='None' or r['actual']['status']=='None':continue
        assert i==0 and queue[k]==cases[k]=='None' and r['actual']['status']=='False'
        cases[k]='False';deep.append(r['plant'])
    pending=[k for k,v in cases.items() if v=='None']
    print(total,len(expected),first,len(queue),second,len(deep),len(pending),checks,flush=True)
    if pending:
        print(pending[:3]);return
    assert all(v=='False' for v in cases.values())
    for n in ('header_rest.py','three41rest.py','three41hard.py','three41retry.py','three41sat.py','header_suffix.py','header_deep.py'):
        sources.add(P.with_name(n))
    out=dict(layouts_per_frame=total,coords=src['coordinates'],after_matching=[co['totals'][2] for co in src['cohorts']],caps=first,second_caps=second,final_caps=0,plants=plants,deep_plants=deep,checks=checks,hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in sorted(sources)})
    P.with_suffix('.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':main()
