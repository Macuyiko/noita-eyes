import hashlib
import itertools
import json
import random
from pathlib import Path

from run import HERE,ROOT,NAMES,WINDOWS,matrix,field_analysis,objhash


def multiply(x,y,kind):
    if kind=='dihedral':
        a,e=x%42,x//42;b,f=y%42,y//42
        return (a+(-1 if e else 1)*b)%42+42*((e+f)%2)
    c,a=x%7,x//7;d,b=y%7,y//7;v,k=a%4,a//4;w,l=b%4,b//4
    T=[0,2,3,1]
    for _ in range(k):
        w=T[w]
    return (c+d)%7+7*((v^w)+4*((k+l)%3))


def project(x,kind):
    return x//42 if kind=='dihedral' else (x//7)//4


def group_check(kind):
    table=[[multiply(x,y,kind) for y in range(84)] for x in range(84)]
    p=2 if kind=='dihedral' else 3
    assert all(table[0][x]==table[x][0]==x for x in range(84))
    assert all(any(table[x][y]==table[y][x]==0 for y in range(84)) for x in range(84))
    for x,y,z in itertools.product(range(84),repeat=3):
        assert table[table[x][y]][z]==table[x][table[y][z]]
    assert any(table[x][y]!=table[y][x] for x in range(84) for y in range(84))
    assert all(project(table[x][y],kind)==(project(x,kind)+project(y,kind))%p
               for x in range(84) for y in range(84))
    assert all(sum(project(x,kind)==value for x in range(84))==84//p for value in range(p))
    return dict(group=kind,order=84,prime=p,associativity_cases=84**3,
                table_sha256=objhash(table),status='PASS')


def plant(seed,kind,lengths):
    rng=random.Random(seed);initial=[-1]+rng.sample(range(83),83);offsets=rng.sample(range(1,84),37)
    positions=[(p,t) for p,n in enumerate(lengths) for t in range(n)];parent={x:x for x in positions}
    def root(x):
        while parent[x]!=x:
            x=parent[x]
        return x
    for a,s,b,t,n in WINDOWS:
        for i in range(1,n):
            parent[root((a,s+i))]=root((b,t+i))
    codes={root(x):rng.choice(offsets) for x in positions};rows=[];inputs=[]
    for p,n in enumerate(lengths):
        board=initial[:];blank=0;row=[];ops=[]
        for t in range(n):
            d=codes[root((p,t))];v=multiply(blank,d,kind);c=board[v]
            assert c!=-1
            row.append(c);ops.append(d);board[blank],board[v]=board[v],board[blank];blank=v
        rows.append(row);inputs.append(ops)
    M,_=matrix(rows,0,4);prime=2 if kind=='dihedral' else 3
    q=[0]+[initial.index(c) for c in range(83)];projection=[project(x,kind) for x in q]
    assert all(sum(c*x for c,x in zip(row,projection))%prime==0 for row in M)
    analysis=field_analysis(M,prime);assert analysis['status']=='UNRESOLVED'
    assert all(len({projection[i] for i in g})==1 and len(g)<=84//prime for g in analysis['classes'])
    return dict(seed=seed,group=kind,prime=prime,source_sha256=objhash(rows),input_sha256=objhash(inputs),
                key_sha256=objhash(initial),rank=analysis['rank'],largest_class=len(analysis['classes'][0]),status='PASS')


def main():
    # Elementary arithmetic underlying the proof, not group classification by lookup.
    n7=[d for d in range(1,13) if 12%d==0 and d%7==1];assert n7==[1]
    n3=[d for d in range(1,5) if 4%d==0 and d%3==1];assert n3==[1,4]
    assert 12-1-4*(3-1)==3
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert len(full)==9 and sum(map(len,full.values()))==1036
    groups=[group_check(kind) for kind in ('dihedral','a4_product')]
    controls=[plant(632100+i,'dihedral' if i<2 else 'a4_product',
                    [len(full[p]) for p in NAMES]) for i in range(4)]
    target=json.loads((HERE/'result.json').read_bytes())
    assert all(next(f for f in case['fields'] if f['prime']==p)['status']=='RESIDUE_CAPACITY_CONTRADICTION'
               for case in target['results'] for p in (2,3))
    files=[ROOT/'data/corpus.json',HERE/'result.json',HERE/'run.py',HERE/'NONABELIAN_PLAN.md',Path(__file__)]
    out=dict(hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
             sylow7_possible_counts=n7,quotient_sylow3_possible_counts=n3,
             groups=groups,controls=controls,scope='Every regular position group of order84, same input-word/reset hypotheses')
    (HERE/'nonabelian.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print('PASS: two nonabelian groups,1185408 associativity triples,four physical sources; both target prime obstructions present')


if __name__=='__main__':
    main()
