import itertools
import json
from hashlib import sha256
from pathlib import Path


def groups(columns):
    g = [{x} for x in range(83)]
    for column in columns.values():
        affected = [c for c in g if not c.isdisjoint(column)]
        for c in affected:
            g.remove(c)
        g.append(set.union(*affected))
    return sorted(g,key=lambda c:(len(c),min(c)))


def fives(components):
    ways = {0:[()]}
    for c in components:
        for i in range(5-len(c),-1,-1):
            ways.setdefault(i+len(c),[]).extend(tuple(sorted((*prev,*c))) for prev in ways.get(i,[]))
    return ways.get(5,[])


def main():
    src=Path('data/corpus.json')
    p=json.loads(src.read_bytes())['full']
    columns={}
    for j in range(32):
        col=[p['E2'][39+j],p['E2'][74+j]]
        if j<23:
            col.extend([p['W1'][34+j],p['W1'][64+j]])
        columns[f'E2:{39+j}']=col
    for i in range(33,99):
        col=[p['E5'][i],p['W4'][i+1+(i>=66)]]
        if i>=69:
            col.append(p['E4'][i-1])
        columns[f'E5:{i}']=col
    # Gate: propagate held class membership in generated class-preserving copies.
    import random
    rng=random.Random(2033)
    for _ in range(16):
        aux=set(rng.sample(range(83),5))
        synth={k:rng.choices(sorted(aux if rng.randrange(83)<5 else set(range(83))-aux),k=len(v)) for k,v in columns.items()}
        assert tuple(sorted(aux)) in fives(groups(synth))
    # Freeze each repeat-only policy within its own source window.
    from collections import Counter
    weak={}
    for name,panel,start,length,offset,width in [
        ('four','E2',39,23,0,4),('east','E2',39,32,0,2),
        ('west1','E5',33,33,0,2),('west2','E5',66,33,0,2),
        ('late','E5',69,30,0,3)]:
        cnt=Counter(p[panel][start:start+length])
        for i in range(start,start+length):
            if cnt[p[panel][i]]>1:
                weak[f'{name}:{i}']=columns[f'{panel}:{i}'][offset:offset+width]
    weak_components=groups(weak)
    counts=[1,0,0,0,0,0]
    for part in weak_components:
        for i in range(5,len(part)-1,-1):
            counts[i]+=counts[i-len(part)]
    print('weak',len(weak),len(weak_components[-1]),counts[5])
    c=groups(columns)
    assert not fives(c)
    rescued={}
    for key in columns:
        comp=groups({k:v for k,v in columns.items() if k!=key})
        sets=fives(comp)
        if sets:rescued[key]=sets
    # Independent check: for each candidate, identify every mixed column directly.
    for key,sets in rescued.items():
        for candidate in sets:
            s=set(candidate)
            assert [k for k,col in columns.items() if s.intersection(col) and set(col)-s]==[key]
    print([len(x) for x in c],len(rescued),sum(map(len,rescued.values())),rescued)
    out=dict(weak_five_sets=counts[5],weak_components=[sorted(x) for x in weak_components],components=[sorted(x) for x in c],rescues=rescued,columns=columns,
             scope='Raw0. Same input within each indicated column. E2 copies at lag35 for 32 cells, W1 copies raw34,64 join first23. E5 raw33:99 aligned W4 skipping raw67; E4 raw68:98 joins final30. All exposed. Only common invariant output-class membership tested.',
             plant_seed=2033,plants=16,hashes={str(f):sha256(f.read_bytes()).hexdigest() for f in (src,Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=1))


if __name__=='__main__':
    main()
