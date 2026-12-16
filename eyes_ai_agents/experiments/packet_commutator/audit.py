from check import HERE,ROOT,load_corpus,packet
from itertools import combinations
import json,hashlib,math
def verify():
    c=load_corpus();result=json.loads((HERE/'result.json').read_text());report={}
    for trim,v in result.items():
        t=int(trim)
        G=list(zip(c['W1'][29+t:57],c['E2'][34+t:62]));S=list(zip(c['E1'][33+t:50],c['W1'][33+t:50]))
        for w in v['wins']:
            a,b=w['a'],w['b'];q=w['chart'];bypos=sorted(range(83),key=q.__getitem__)
            after=bypos[a:a+b]+bypos[:a]+bypos[a+b:]
            g={x:bypos[(i+1)%83] for i,x in enumerate(bypos)}
            # Moving the first packet past the second maps each old coordinate to its new coordinate.
            s={x:bypos[after.index(x)] for x in bypos}
            assert all(g[x]==y for x,y in G) and all(s[x]==y for x,y in S)
            disagree=tuple(sorted(x for x in bypos if g[s[x]]!=s[g[x]]))
            assert list(disagree)==w['disagree'] and len(disagree)==3
            orbit={disagree};todo=[disagree]
            for triple in todo:
                for f in (g,s):
                    target=tuple(sorted(f[x] for x in triple))
                    if target not in orbit:orbit.add(target);todo.append(target)
            assert len(orbit)==math.comb(83,3)
            report[f'{trim}/{a}/{b}']=dict(triples=len(orbit),parity=a*b%2,chart_hash=hashlib.sha256(bytes(q)).hexdigest())
    # Direct composition with the independently generated control layout.
    plant=json.loads((HERE/'plant.json').read_text());q=plant['chart']
    out=(HERE/'plant.out').read_text().splitlines()
    word=out[0].split();assert word[0]=='w';sg,l,r=map(int,word[1:4]);qc=list(map(int,word[4:]))
    for chart,sign,left,right in [(q,1,17,29),(qc,sg,l,r)]:
        P=packet(83,2,6);pinv=[P.index(i) for i in range(83)]
        for line in (HERE/'edges2.in').read_text().splitlines():
            op,x,y=map(int,line.split());pos=chart[x];assert pos>=0 and chart[y]>=0
            if op==0:new=(pos+1)%83
            elif op==1:new=P[pos]
            else:
                u=(pos+left)%83;new=((P[u] if sign==1 else pinv[u] if sign==-1 else u)+right)%83
            assert new==chart[y]
    runs=[list(map(int,l.split())) for l in (HERE/'extend.out').read_text().splitlines()]
    assert len(set(map(tuple,runs)))==8 and all(r[-2:]==[13861,0] for r in runs)
    fs=[p for p in HERE.iterdir() if p.is_file() and p.suffix in ('.cpp','.py','.out','.json','.in') and p.name not in ('audit.json','registration.json')]+[ROOT/'data/corpus.json']
    (HERE/'audit.json').write_text(json.dumps(dict(witnesses=report,cases=sum(r[-2] for r in runs),sha256={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in fs},coordinates='zero-based header-inclusive half-open'),indent=2))
if __name__=='__main__':verify()
