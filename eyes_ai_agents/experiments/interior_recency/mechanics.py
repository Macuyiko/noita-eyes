"""N79 compact recency mechanics and tiny preflight, standard library only."""
import itertools
import random


def literal(deck,k,row):
    d=list(deck);slots=[];sides=[]
    for c in row:
        i=d.index(c)
        if i==k:return None
        slots.append(i);sides.append(i<k)
        d.pop(i);d.insert(k,c)
    return slots,sides


def compact(deck,k,row,sides):
    initial={c:i for i,c in enumerate(deck)}
    H=deck[k];last={};slots=[]
    for t,c in enumerate(row):
        if t==0 and c==H:return None
        if c in last:
            u=last[c]
            if u==t-1 or sides[t]!=sides[u+1]:return None
            ahead=sum(u<v<t-1 and sides[v+1]==sides[t] for x,v in last.items())
        else:
            if sides[t]!=(sides[0] if c==H else initial[c]<k):return None
            ahead=sum(v<t-1 and sides[v+1]==sides[t] for x,v in last.items())
            if t and H not in last and H!=c:ahead+=sides[0]==sides[t]
            ahead+=sum(x!=c and x not in last and
                       (initial[c]<i<k or k<i<initial[c]) for x,i in initial.items())
        r=1+ahead
        i=k-r if sides[t] else k+r
        if not 0<=i<len(deck):return None
        slots.append(i);last[c]=t
    return slots


def preflight():
    count=0;invalid=0
    for deck in itertools.permutations(range(4)):
        for k in range(4):
            for row in itertools.product(range(4),repeat=4):
                if any(a==b for a,b in zip(row,row[1:])):continue
                physical=literal(deck,k,row)
                if physical is None:
                    assert row[0]==deck[k]
                    assert all(compact(deck,k,row,bits) is None for bits in itertools.product([False,True],repeat=4))
                    invalid+=1
                else:
                    expected,sides=physical
                    assert compact(deck,k,row,sides)==expected
                    for bits in itertools.product([False,True],repeat=4):
                        got=compact(deck,k,row,bits)
                        assert got is None or (list(bits)==sides and got==expected)
                count+=1
    assert count==10368
    rng=random.Random(2026103079)
    for i in range(64):
        deck=rng.sample(range(7),7);k=i%7
        for _ in range(3):
            d=list(deck);row=[]
            for t in range(30):
                q=rng.choice([j for j in range(7) if j!=k])
                c=d.pop(q);d.insert(k,c);row.append(c)
            slots,sides=literal(deck,k,row)
            assert compact(deck,k,row,sides)==slots
    return {'exhaustive_key_streams':count,'initial_center_forbidden':invalid,
            'degree7_random_keys':64,'degree7_panels':192,'degree7_cells':5760}


if __name__=='__main__':print(preflight())
