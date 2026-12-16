import json
from collections import Counter
from hashlib import sha256
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return sha256(p.read_bytes()).hexdigest()
def repeated(c):
    counts=Counter(tuple(row[i:i+4]) for row in c.values() for i in range(len(row)-3))
    return {p:n for p,n in counts.items() if n>1}
def protected_paths(a,patterns):
    edges=set(range(3))
    for i in range(len(a)-3):
        if tuple(a[i:i+4]) in patterns:edges.update(range(i,i+3))
    paths=[];i=0
    while i<len(a)-1:
        j=i+1
        if i in edges:
            while j in edges:j+=1
        if j+1-i>=4:paths.append(a[i:j+1])
        i=j
    return paths
def occurrences(a,p):return sum(a[i:i+len(p)]==p for i in range(len(a)-len(p)+1))
def statistic(c):
    previous={}
    for name,row in c.items():
        last={};positions=[]
        for i,x in enumerate(row):positions.append(last.get(x,-1));last[x]=i
        previous[name]=positions
    starts=[(n,i) for n,row in c.items() for i in range(len(row))];best=dict(R=0,length=0,distinct=0,witness=None)
    for k,(a,i) in enumerate(starts):
        for b,j in starts[k+1:]:
            if a=='E4' and b=='W4' and j-i==3:continue
            maximum=min(len(c[a])-i,len(c[b])-j,j-i if a==b else 100000)
            if maximum<=best['R']:continue
            q=d=0
            while q<maximum:
                x,y=i+q,j+q
                if c[a][x]==c[b][y]:break
                px,py=previous[a][x],previous[b][y]
                dx=0 if px<i else x-px;dy=0 if py<j else y-py
                if dx!=dy:break
                d+=dx==0;q+=1
            if (q-d,q)>(best['R'],best['length']):best=dict(R=q-d,length=q,distinct=d,witness=[a,i,b,j,q])
    return best
def main():
    r=json.loads((HERE/'result.json').read_bytes())
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h
    c=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,c.values()))==1036
    controls=json.loads((HERE/'controls.json').read_bytes());assert len(controls)==16 and r['admitted']==16
    expected=repeated(c);seen=set();evaluated=[]
    for record in controls:
        assert record['status']=='ADMITTED';out=record['full']
        assert repeated(out)==expected
        key=json.dumps(out,sort_keys=True);assert key not in seen;seen.add(key)
        changed=0
        for name,a in c.items():
            b=out[name];assert Counter(a)==Counter(b) and Counter(zip(a,a[1:]))==Counter(zip(b,b[1:]))
            assert a[:4]==b[:4] and a[-1]==b[-1];changed+=sum(x!=y for x,y in zip(a,b,strict=True))
            for path in protected_paths(a,expected):assert occurrences(a,path)==occurrences(b,path)
        assert changed==record['changed'] and changed>=64
        assert out['E4'][68:102]==c['E4'][68:102] and out['W4'][71:105]==c['W4'][71:105]
        assert out['E4'][101:105]==c['E4'][101:105] and out['W4'][104:108]==c['W4'][104:108]
        evaluated.append(dict(seed=record['seed'],statistic=statistic(out)))
    actual=statistic(c);assert actual==r['actual'] and evaluated==r['controls']
    assert sum(v['statistic']['R']>=actual['R'] for v in evaluated)==r['at_least_actual']
    a,i,b,j,n=actual['witness'];left=c[a][i:i+n];right=c[b][j:j+n]
    assert len(left)-len(set(left))==actual['R'];f=dict(zip(left,right,strict=True))
    assert all(f[x]==y for x,y in zip(left,right,strict=True)) and len(set(f.values()))==len(f)
    out=dict(status='PASS',full_exhaustive_scans=17,all_control_invariants=True,
             result_sha256=sha(HERE/'result.json'),auditor_sha256=sha(Path(__file__)))
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
