from fork_deadline_links import *
from collections import Counter
import fork_deadline_links as link
P=Path(__file__)
def dates(k):
    r=data[k]
    def compatible(t):
        for c in set(r[1:]):
            for lo,hi in [(1,t),(t+1,len(r))]:
                loc=[i for i in range(lo,hi) if r[i]==c]
                if not loc:continue
                if hi==t and t<len(r) and r[t]==c:
                    if any((t-i)%83 not in H-{0} for i in loc):return False
                elif not any(all((j-i)%83 in H-{0} for i in loc) for j in R):return False
        return True
    return [t for t in range(1,len(r)+1) if compatible(t)]
def check(x,h):
    assert set(x['root'])==set(x['perm'])==set(R)
    inv=[x['perm'].index(i) for i in R]
    assert inv[0] not in h and all(i-1 not in h for i in h if i)
    hh={}
    for k,t in zip(keys,x['times']):
        rank=[x['root'].index(i) for i in R]
        for j,c in enumerate(data[k][1:],1):
            a=hh[k,j]=rank[c]
            assert a in h and (a==0)==(j==t)
            rank=[inv[i] if not a else (i-1)%83 for i in rank]
    assert set(hh.values())==set(x["used"])<=h
    assert sum(hh[a]==hh[b] for a,b in setup(data)[0].values() if a[0]=='E4')==13
    assert hashlib.sha256(json.dumps([x['root'],x['perm']]).encode()).hexdigest()==x['hash']
    if h==H:assert hh['E4',22]==2 and x['times'][2]==24
def main():
    files=[P,CORPUS,link.P,P.with_name('fork_deadline_links.c'),P.with_name('rotation_lower.py'),P.with_name('paperclip_three_distances.py')]
    for suffix in ['42','links','link_small','trio','smaller']:
        path=P.with_name('fork_deadline_'+suffix+'.json');files.append(path)
        doc=json.loads(path.read_text())
        for fn,z in doc['hashes'].items():
            f=CORPUS if fn==CORPUS.name else P.with_name(fn)
            assert hashlib.sha256(f.read_bytes()).hexdigest()==z
        if suffix=='links':base=doc
        if suffix=='link_small':small=doc
    dd={k:dates(k) for k in keys}
    assert [list(t) for t in product(*dd.values())]==[r[0] for r in base['records']]
    for i in dd['E5']:
        if i!=24:assert any(data[k][i]==data['E5'][i] and min(dd[k])>i for k in keys[:2])
    winners=[]
    for times,ok,n in base['records']:
        assert ok>=0
        if not ok:continue
        x=physical(data,times,H,[domains(data,k,t,H) for k,t in zip(keys,times)],3000)[2]
        check(x,H);winners.append(x)
    for row in small['records']:check(row['witness'],set(row['layout']))
    print(dd,Counter(len(x["used"]) for x in winners),[x['witness']['times'] for x in small['records']])
    P.with_suffix('.json').write_text(json.dumps(dict(dates=dd,keys=winners,coordinates='raw zero-based header inclusive. raw1 common reset',hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
if __name__=='__main__':
    threading.stack_size(32*1024*1024)
    with ThreadPoolExecutor(1) as pool:pool.submit(main).result()

