from hold2_size import *
import statistics
src=Path(__file__)
def f(x):return src.with_name('hold2_'+x)
def records(x):return list(map(json.loads,f(x+'.jsonl').read_text().splitlines()))
def verify(rows,w,k):
    shifts={int(x):y for x,y in w['shifts'].items()}
    assert set(shifts.values())==set(w['rot']) and len(set(w['rot']))==2
    assert sorted(w['deck'])==list(range(83)) and len(shifts)==k
    assert digest(bytes(w['deck']+[shifts.get(j,255) for j in range(82)]))==w['key_sha256']
    used=set()
    for a,b,l,r in windows:
        for name in (a,b):
            loc={x:i for i,x in enumerate(w['deck'])}
            p=0;hidden=w['deck'][82];tape=[]
            for x in rows[name][1:r]:
                i=loc[x];assert i!=82
                y=(i-p)%82;tape.append(y);used.add(y)
                p=(p+shifts[y])%82
                loc[hidden]=i;loc[x]=82;hidden=x
            assert tape==w['tapes'][name]
        assert sum(x!=y for x,y in zip(w['tapes'][a],w['tapes'][b]))<=(4 if a=='E1' else 8)
    assert used==set(shifts)
def stats(g):
    counts=Counter(r.get('best',99) for r in g)
    return dict(n=len(g),distribution=dict(sorted(counts.items())),median=statistics.median(r['best']for r in g if 'best'in r),
                le22=sum(k<=22 for r in g for k in [r.get('best',99)]),le20=sum(r.get('best',99)<=20 for r in g),lt20=sum(r.get('best',99)<20 for r in g),deep20=sum(r.get('size',99)<=20 for r in g),deep22=sum(r.get('size',99)<=22 for r in g))
if __name__=='__main__':
    old,first,deep=map(records,['null','size','deep'])
    assert len(old)==len(first)==len(deep)==1001
    for o,s,r in zip(old,first,deep):
        rows=generate(o['m'],o['seed']) if o['m'] else real
        assert digest(json.dumps(rows).encode())==o['sha']==s['sha']==r['sha']
        for v,key,cap in [(s,'w','size'),(r,'w','size'),(r,'key','best')]:
            if key in v:verify(rows,v[key],v[cap])
        assert r.get('best',99)==min(r.get('size',99),s.get('size',99),r.get('warm',99))
        if o['status']=='fit':assert r['best']<=len(o['w']['shifts'])
    print(deep[0]['best'],deep[0]['key']['rot'],deep[0]['key']['costs'],deep[0]['source'])
    report={}
    for m in (1,2):
        g=[r for r in deep if r['m']==m]
        for tag,v in [('all',g),('previous',[r for r in g if r['prior']=='fit']),('fits',[r for r in g if 'best'in r])]:
            rec=stats(v);print(m,tag,rec);report[str(m)+tag]=rec
        print(Counter(r['prior']for r in g if 'best'not in r))
    paths=[C,src,dll]+[f(p)for p in ['size.py','size.c','deep.py','size.jsonl','deep.jsonl','null.py','null.jsonl','null_audit.json','edit.py','walk.py','sched.py','pack.json']]+[src.with_name(v+'.py')for v in ['branch_min','branch_phase','hold_class']]
    src.with_suffix('.json').write_text(json.dumps(dict(scope='raw zero-based header-inclusive [1,50) and [1,43), shared reset, exposed, 99 is no fit',report=report,real=deep[0]['key'],hashes={v.name:digest(v.read_bytes())for v in paths}),indent=2))
