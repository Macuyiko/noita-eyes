"""Independent finite check of the disjunction learned at the first unreadable card."""
import itertools
import random


def run(root,moves,tags,row):
    deck=list(root);bits=[]
    for c in row:
        tag=tags[deck.index(c)]
        if not tag:break
        bits.append(tag);deck=[deck[x] for x in moves[tag-1]]
    return bits


def audit():
    rng=random.Random(1645);cases=0;good=0
    for _ in range(60):
        n=6;tags=[0,0,0,1,1,2];rng.shuffle(tags)
        moves=[rng.sample(range(n),n) for k in (0,1)]
        reference=rng.sample(range(n),n);deck=reference.copy();row=[]
        for i in range(7):
            h=rng.choice([j for j,v in enumerate(tags) if v])
            row.append(deck[h]);deck=[deck[x] for x in moves[tags[h]-1]]
        candidate=rng.sample(range(n),n);bad=run(candidate,moves,tags,row)
        if len(bad)==len(row):continue
        model=list(range(n));disj=set()
        for i,c in enumerate(row[:len(bad)+1]):
            for h in range(n):
                t=tags[model.index(h)]
                if (i==len(bad) and t) or (i<len(bad) and t==3-bad[i]):
                    disj.add((c,h))
            if i<len(bad):model=[model[x] for x in moves[bad[i]-1]]
        assert not any(candidate[h]==c for c,h in disj)
        for root in itertools.permutations(range(n)):
            if len(run(root,moves,tags,row))>len(bad):
                good+=1;assert any(root[h]==c for c,h in disj)
        cases+=1
    print(cases,good)
    return cases,good

if __name__=='__main__':audit()
