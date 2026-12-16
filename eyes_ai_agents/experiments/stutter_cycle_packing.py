"""Pack exact one-shuffle crib constraints into disjoint permutation cycles."""
from collections import Counter, defaultdict
from functools import reduce
from itertools import permutations
from math import gcd
from pathlib import Path
import hashlib
import json
import random

HERE=Path(__file__).resolve().parent


def components(words,rows):
    graph=defaultdict(list)
    for word,row in zip(words,rows):
        for t,(letter,card) in enumerate(zip(word,row)):
            h,c=('h',letter),('c',card)
            graph[h].append((c,t))
            graph[c].append((h,-t))
    seen=set()
    parts=[]
    for root in graph:
        if root in seen:
            continue
        offsets={root:0}
        todo=[root]
        period=0
        while todo:
            u=todo.pop()
            for v,dt in graph[u]:
                z=offsets[u]+dt
                if v in offsets:
                    period=gcd(period,z-offsets[v])
                else:
                    offsets[v]=z
                    todo.append(v)
        seen.update(offsets)
        parts.append((offsets,period))
    return sorted(parts,key=lambda p:-len(p[0]))


def solve(words,rows,n,guard):
    parts=components(words,rows)
    def eligible(offsets,period,d):
        if period%d:
            return False
        slots={(kind,z%d) for (kind,_),z in offsets.items()}
        return len(slots)==len(offsets) and (not guard or all(('h',(z+1)%d) not in slots for kind,z in slots if kind=='h'))
    options_by_component=[(offsets,{d for d in range(1,n+1) if eligible(offsets,period,d)}) for offsets,period in parts]
    if any(not lengths for _,lengths in options_by_component):
        return None
    options_by_component.sort(key=lambda entry:(len(entry[1]),-len(entry[0])))
    def place(i,cycles,spare):
        if i==len(parts):
            return cycles
        offsets,lengths=options_by_component[i]
        # Opening a new cycle fixes its phase; merging may require any phase.
        options=[(k,d,s) for k,(d,_) in enumerate(cycles) for s in range(d)]
        options.extend((len(cycles),d,0) for d in range(1,spare+1))
        for k,d,s in options:
            if d not in lengths:
                continue
            new=k==len(cycles)
            slots={} if new else dict(cycles[k][1])
            for (kind,name),z in offsets.items():
                slot=(kind,(s+z)%d)
                if slot in slots:
                    break
                slots[slot]=name
            else:
                if guard and any(('h',(z+1)%d) in slots for kind,z in slots if kind=='h'):
                    continue
                updated=cycles.copy()
                if new:
                    updated.append((d,slots))
                else:
                    updated[k]=(d,slots)
                result=place(i+1,updated,spare-(d if new else 0))
                if result is not None:
                    return result
        return None
    cycles=place(0,[],n)
    if cycles is None:
        return None
    deck=list(range(n))
    move=list(range(n))
    fixed={}
    heads={}
    base=0
    for d,slots in cycles:
        for j in range(d):
            move[base+j]=base+(j+1)%d
        for (kind,z),value in slots.items():
            if kind=='h':
                heads[value]=base+z
            else:
                fixed[base+z]=value
        base+=d
    unused=iter(sorted(set(deck)-set(fixed.values())))
    deck=[fixed[i] if i in fixed else next(unused) for i in deck]
    assert sorted(move)==sorted(deck)==list(range(n))
    assert len(set(heads.values()))==len(heads)
    assert not guard or not (set(heads.values()) & {move[h] for h in heads.values()})
    for word,row in zip(words,rows):
        state=deck.copy()
        for letter,card in zip(word,row):
            assert state[heads[letter]]==card
            state=[state[j] for j in move]
    return dict(deck=deck,move=move,heads=heads)


def oracle(words,rows,n,guard):
    # Use slot names to put seen heads at consecutive indices without loss.
    chars=sorted(set(''.join(words)))
    for move in permutations(range(n)):
        if guard and set(move[:len(chars)]) & set(range(len(chars))):
            continue
        for deck in permutations(range(n)):
            for w,row in zip(words,rows):
                state=deck
                for a,c in zip(w,row):
                    if state[chars.index(a)]!=c:
                        break
                    state=tuple(state[j] for j in move)
                else:
                    continue
                break
            else:
                return True
    return False


def main():
    corpus=HERE.parent/'data/corpus.json'
    prior=HERE/'stutter_binary_partitions.json'
    files=[HERE/'english_grimm_source'/('en_'+k+'.txt') for k in ('letters','space')]
    texts=dict(zip(('letters','space'),[p.read_text().strip() for p in files]))
    rows=[json.loads(corpus.read_bytes())['full'][k][25:50] for k in ('E1','W1')]
    rng=random.Random(1729)
    for _ in range(150):
        ws=[''.join(rng.choices('ab',k=3)) for _ in range(2)]
        rs=[rng.choices(range(4),k=3) for _ in ws]
        for guard in (False,True):
            assert (solve(ws,rs,4,guard) is not None)==oracle(ws,rs,4,guard)
    for _ in range(24):
        ws=[''.join(rng.choices('abcdef',k=25)) for _ in range(2)]
        deck=rng.sample(range(83),83)
        rs=[[] for _ in ws]
        for t in range(25):
            for w,row in zip(ws,rs):
                row.append(deck[2*('abcdef'.index(w[t]))])
            deck=deck[1:]+deck[:1]
        assert solve(ws,rs,83,True) is not None
    data=json.loads(corpus.read_bytes())['full']
    records=[]
    for k,i,j,f,status in json.loads(prior.read_bytes())['target']:
        if status!='one passes':
            continue
        ws=[texts[k][z:z+25] for z in (i,j)]
        if f:
            ws.reverse()
        order=[t for lo,hi in ((0,4),(4,8),(8,12),(12,25)) for t in reversed(range(lo,hi))]
        control=[''.join(w[t] for t in order) for w in ws]
        cases=[[solve(w,rows,83,g) for g in (False,True)] for w in (ws,control)]
        # Freeze the source offsets/orientation, and give both model variants
        # complete freedom to refit a physical deck at each additional cell.
        starts=(j,i) if f else (i,j)
        extension=[]
        for guard,key in enumerate(cases[0]):
            if key is None:
                extension.append(None)
                continue
            n=25
            while n<min(len(data['E1'])-25,len(data['W1'])-25,*(len(texts[k])-z for z in starts)):
                trial=[texts[k][z:z+n+1] for z in starts]
                actual=[data[p][25:25+n+1] for p in ('E1','W1')]
                if solve(trial,actual,83,guard) is None:
                    break
                n+=1
            extension.append(n)
        records.append(dict(source=[k,i,j,f],keys=cases,max_right_length=extension))
    print([[sum(r['keys'][i][g] is not None for r in records) for g in range(2)] for i in range(2)])
    paths=files+[corpus,prior,Path(__file__)]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=records,oracle_checks=300,physical_plants=24,coords='E1/W1 raw [25,50); shared entry deck; heads only for used crib symbols',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})))


if __name__=='__main__':
    main()


