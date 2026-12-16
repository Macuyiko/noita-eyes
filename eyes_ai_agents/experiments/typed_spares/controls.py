from verify_paths import *
def run():
    rng=random.Random(1041);raw=list(load_corpus().values())
    template=json.loads((HERE.parent/'six_clock_words/plant.json').read_text())['words']
    keys=[]
    for trial in range(12):
        # Distribute the fixed label colours across active positions at random.
        bank=set(c for c in range(83) if c%5 in (3,4))
        c0=rng.choice(sorted(set(range(83))-bank));c1=rng.choice(sorted(bank))
        init=sorted(set(range(83))-{c0,c1});rng.shuffle(init)
        perm=list(range(81))
        for side in (False,True):
            group=[i for i,c in enumerate(init) if (c in bank)==side]
            shuffled=group[:];rng.shuffle(shuffled)
            for i,j in zip(group,shuffled):perm[i]=j
        rows=[]
        for word in template:
            deck=init.copy();hold=[c0,c1];out=[]
            for h in word:
                c=deck[h];out.append(c);j=int(c in bank)
                hold[j],deck[h]=deck[h],hold[j];old=deck[:]
                for i,z in enumerate(perm):deck[z]=old[i]
            rows.append(out)
        assert failures(gaps(rows),bank)==0
        small,large=first_hit(rows,bank);assert c0 in large and c1 in small
        assert all(bank.isdisjoint(g) or bank.issuperset(g) for g in groups(rows,7,1))
        words=[positions(r,bank,[c0,c1]) for r in rows]
        eq=[(words[j][t+k],words[i][s+k],t-s) for i,s,j,t,n in spec for k in range(1,n)]
        for side,cap in [(True,len(bank)-1),(False,82-len(bank))]:
            E=[e for e in eq if (e[0] in bank)==side]
            assert not contradiction(E,cap) and all(g[2] for g in components(E,cap))
        keys.append(dict(key=hashlib.sha256(bytes(init+[c0,c1]+perm)).hexdigest(),cipher=hashlib.sha256(bytes(sum(rows,[]))).hexdigest()))
    bestbank={c for c in range(83) if c%5 in (3,4)}
    gapfail=[(c,ys) for c,ys in gaps(raw) if all((y in bestbank)!=(c in bestbank) for y in ys)]
    print('best-rule conflicts',gapfail)
    files=list(HERE.glob('*.py'))+[HERE/'digits.json',HERE/'omissions.json',ROOT/'data/corpus.json',HERE.parent/'six_clock_words/plant.json',HERE.parent/'stationary_spare_width/ties.py']
    (HERE/'result.json').write_text(json.dumps(dict(controls=keys,coordinates='zero-based header-inclusive half-open',best_rule_conflicts=gapfail,sha256={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),indent=2))
if __name__=='__main__':run()
