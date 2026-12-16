from weak_fixed import *
Z=Path(__file__)
src=Z.with_name('weak_fixed.py')
def audit(key,panels,n):
    deck,p,H=key
    for k in panels:
        for i,c in enumerate(D[k][:n]):
            h=(deck.index(c)-i)%83
            assert h in H
            if h==0:break
def check(task):
    idx,p,ab,panels=task
    r=[]
    for n in range(1,26):
        y=solve(p,*ab,panels=panels,n=n)
        if 'key'in y:audit(y['key'],panels,n)
        r.append(y)
        if y['status']=='False':break
    print(idx,panels,len(r),r[-1]['status'],flush=True)
    return dict(idx=idx,panels=panels,results=r)
if __name__=='__main__':
    source=Z.with_name('weak_fixed.json')
    rec=json.loads(source.read_bytes())['results']
    other=[k for k in D if k not in ('W1','E2')]
    todo=[]
    for i,x in enumerate(rec):
        if i<13:continue
        for y in x['results']:
            if 'key' in y:
                todo.extend((i,x['p'],y['ab'],ks) for ks in [other]+[[k] for k in other])
    with ProcessPoolExecutor(8) as pool:r=list(pool.map(check,todo))
    files=[Z,C,V,J,src,source,weak,Z.with_name('weak_gap.py'),Z.with_name('fresh_clock.py'),Z.with_name('column_orbit.py')]
    Z.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in files},coordinates='W1 E2 raw0 full 47 links, one double pair, other raw[0,n) through first trigger',results=r))+'\n')
