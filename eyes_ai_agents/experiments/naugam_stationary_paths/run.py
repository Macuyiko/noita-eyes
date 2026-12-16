from pathlib import Path
import json
import itertools
import random
import subprocess
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
IMAGE='sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06'
base=['docker','run','--rm','-i','--cpus=1','--mount',f'type=bind,source={HERE},target=/out','-w','/out','--entrypoint']
def solve(n,rows):
    text=f'{n} {len(rows)}\n'+''.join(' '.join(map(str,[len(r)]+r))+'\n' for r in rows)
    p=subprocess.run(base+['/out/paths',IMAGE],input=text,capture_output=True,text=True,check=True,timeout=120)
    return [list(map(int,s.split())) for s in p.stdout.splitlines()]
def legal(order,rows):
    for r in rows:
        s=order.copy()
        for c in r:
            if c in s:
                j=s.index(c)
                if j+1==len(s):
                    return False
                s[j],s[j+1]=s[j+1],s[j]
    return True
def main():
    subprocess.run(base+['g++',IMAGE,'-std=c++17','-O3','paths.cpp','-o','paths'],check=True)
    rng=random.Random(1010)
    d=json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,d.values()))==1036
    checks=0
    for _ in range(4):
        rows=[[rng.randrange(9) for _ in range(10)] for j in range(3)]
        seen=solve(9,rows)
        actual={tuple(sorted(group)) for group in seen}
        for k in (2,3,4):
            for chosen in itertools.combinations(range(9),k):
                assert (chosen in actual)==any(legal(list(p),rows) for p in itertools.permutations(chosen))
                checks+=1
    # Blind small-group recovery on a planted full-size path system.
    sizes=[2]+[3]*27
    source=list(range(83));rng.shuffle(source)
    edges=[i for i in range(83) if i not in {sum(sizes[:j+1])-1 for j in range(len(sizes))}]
    plant=[]
    for r in d.values():
        s=source.copy();out=[]
        for _ in r:
            h=rng.choice(edges);out.append(s[h]);s[h],s[h+1]=s[h+1],s[h]
        plant.append(out)
    records={}
    for name,rows in [('plant',plant),('ordinary',list(d.values())),('external',[r[1:] for r in d.values()])]:
        assert {c for r in rows for c in r}==set(range(83))
        groups=solve(83,rows)
        assert all(legal(g,rows) for g in groups)
        if name=='plant':
            found={tuple(sorted(g)) for g in groups}
            assert all(tuple(sorted(source[sum(sizes[:i]):sum(sizes[:i+1])])) in found for i in range(len(sizes)))
        records[name]=groups
        print(name,[sum(len(g)==k for g in groups) for k in (2,3,4)],flush=True)
    import hashlib
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    (HERE/'groups.json').write_text(json.dumps(dict(groups=records,tiny_checks=checks,plant=plant,source=source,
             key_sha256=hashlib.sha256(bytes(source)).hexdigest(),hashes={str(p.relative_to(ROOT)):sha(p) for p in [ROOT/'data/corpus.json',HERE/'paths.cpp',Path(__file__)]}),indent=2))
if __name__=='__main__':
    main()
