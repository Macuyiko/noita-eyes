from fit import *
from collections import Counter
from math import comb,prod
import hashlib
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def partitions(n,cap):
    if not n:yield ()
    for j in range(1,min(cap,n)+1):
        for rest in partitions(n-j,j):yield (j,)+rest
def check_groups():
    groups={}
    for ln in (HERE/'orbits.txt').read_text().splitlines():
        if ln[:2] not in ('7 ','8 '):continue
        d,i,size,orbs=ln.split();groups[int(d),int(i)]=sorted(map(int,orbs.split(',')))
    result={7:[],8:[]}
    for ln in (HERE/'generators.txt').read_text().splitlines():
        if ln[:2] not in ('7 ','8 '):continue
        d,i,s=ln.split();d=int(d);i=int(i)
        generators=[list(map(int,p.split(','))) for p in s.split(';')]
        free=set(range(1<<d));sizes=[]
        while free:
            root=free.pop();queue=[root]
            for v in queue:
                for p in generators:
                    w=action(p,v)
                    if w in free:free.remove(w);queue.append(w)
            sizes.append(len(queue))
        assert sorted(sizes)==groups[d,i]
        # Force each orbit in turn, observing whether other complete orbits fill to 83.
        maximum=0
        for j,k in enumerate(sizes):
            if k>83:continue
            possible=1<<k
            for h,l in enumerate(sizes):
                if h!=j:possible|=possible<<l
            if (possible>>83)&1:maximum=max(maximum,k)
        result[d].append(maximum)
    assert len(result[7])==7 and len(result[8])==50
    caps={d:max(prod(comb(s,s//2) for s in part) for part in partitions(d,d-1)) for d in (7,8)}
    assert caps=={7:20,8:40} and max(result[7])==0 and max(result[8])==48
    return {d:dict(transitive_group_count=len(r),transitive_max=max(r),intransitive_bound=caps[d]) for d,r in result.items()}
def main():
    groups=check_groups()
    maps=getmaps()
    A,B,chart=[list(map(int,row.split())) for row in (HERE/'full_witness.txt').read_text().splitlines()]
    assert sorted(A)==sorted(B)==list(range(8)) and len(set(chart))==83
    for p,m in zip([A,B],maps):
        assert {action(p,v) for v in chart}==set(chart)
        for x,y in m:assert action(p,chart[x])==chart[y]
    assert [len(graph(maps[:n])[0][0]) for n in [2,3]]==[23,60]
    assert [A[B[i]] for i in range(8)]!=[B[A[i]] for i in range(8)]
    assert all(v.bit_count()%2==0 for v in chart)
    hist={}
    for tag in ['actual','plant']:
        expected=[tuple(map(int,row.split())) for row in (HERE/(tag+'.audit')).read_text().splitlines()]
        got=[];hist[tag]={}
        for k in [0,2,4]:
            h=dict(tuple(map(int,row.split())) for row in (HERE/(tag+str(k)+'.hist')).read_text().splitlines())
            assert sum(h.values())==576**2
            hist[tag][k]=h;got.extend((k,s,count) for s,count in sorted(h.items()))
        assert got==expected
    assert min(min(h) for h in hist['actual'].values())==82
    ctrl=json.loads((HERE/'weight_control.json').read_text())
    assert (HERE/'plant4.fits').read_text().split()==['1','2','37']
    assert all(sum(cnt for n,cnt in hist['plant'][k].items() if n<=37)==int(k==4) for k in [0,2,4])
    for row,word in zip(ctrl['rows'],ctrl['words']):
        current=list(range(8));decoded=[]
        for c in row:
            value=action(inverse(current),chart[c]);decoded.append(chart.index(value))
            step=B if value.bit_count()==4 else A;current=[current[i] for i in step]
        assert word==decoded
    report=dict(corpus_sha256=sha(ROOT/'data/corpus.json'),coordinate_convention='zero-based header-inclusive half-open',specs=specs,largest_components=[23,60],group_caps=groups,histograms=hist,weights=dict(Counter(v.bit_count() for v in chart)),key_sha256=hashlib.sha256(bytes(ctrl['codebook']+ctrl['moves'])).hexdigest(),chart_sha256=hashlib.sha256(bytes(chart)).hexdigest(),files={n:sha(HERE/n) for n in ['fit.py','search.cpp','full_witness.txt','parity.py','parity.cpp','weights.py','control.json','weight_control.json','audit.cpp','check.py','actual.audit','plant.audit','orbits.g','generators.g','orbits.txt','generators.txt','edges.txt']})
    (HERE/'result.json').write_text(json.dumps(report,indent=2))
    print(groups)
if __name__=='__main__':main()
