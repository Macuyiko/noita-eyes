from run import *
def distance(a,b,size):
    """For each slot match an assigned pair, one free side, or two free sides."""
    A={s:c for c,s in a.items()};B={s:c for c,s in b.items()}
    both_free=size-len(A.keys()|B.keys())
    label_free=size-len(a.keys()|b.keys())
    same=sum(s in B and c==B[s] for s,c in A.items())
    left=sum(s not in B and c not in b for s,c in A.items())
    right=sum(s not in A and c not in a for s,c in B.items())
    return size-same-left-right-min(both_free,label_free)
def brute(a,b,n):
    runs=[]
    for table in [a,b]:
        absent=set(range(n))-table.keys();slots=set(range(n))-set(table.values())
        runs.append([dict(table)|dict(zip(absent,per)) for per in itertools.permutations(slots)])
    return min(sum(l[i]!=r[i] for i in range(n)) for l in runs[0] for r in runs[1])
def main():
    rng=random.Random(1004)
    for n in range(3,8):
        for _ in range(30):
            a,b=[dict(list(enumerate(rng.sample(range(n),n)))[:n-3]) for _ in range(2)]
            b={(c+2)%n:s for c,s in b.items()}
            assert brute(a,b,n)==distance(a,b,n)
    key=json.loads(KEY.read_bytes());rows=json.loads(CORPUS.read_bytes())['full'];z=key['recipe']
    maps={p:bound(key['panels'][p]['word'],ct,z) for p,ct in rows.items()}
    # Fixed labels for matching between two words are compared after applying the
    # relative chart automorphism, so one side may be kept in canonical coordinates.
    leaves=defaultdict(list)
    for u,s in enumerate(z):
        if 2*u+1 not in z and 2*u+2 not in z:leaves[s].append(u)
    groups=[v for v in leaves.values() if len(v)>1]
    pairs=list(itertools.combinations(rows,2));best={a+'-'+b:83 for a,b in pairs}
    identities={a+'-'+b:distance(maps[a],maps[b],83) for a,b in pairs}
    for images in itertools.product(*(itertools.permutations(g) for g in groups)):
        slots=list(range(83))
        for group,im in zip(groups,images):
            for u,v in zip(group,im):slots[2*u+1:2*u+3]=[2*v+1,2*v+2]
        transformed={p:{c:slots[i] for c,i in m.items()} for p,m in maps.items()}
        for a,b in pairs:
            pair=a+'-'+b
            best[pair]=min(best[pair],distance(maps[a],transformed[b],83))
    (HERE/'distance.json').write_text(json.dumps(dict(exact_pairwise=best,no_renaming=identities),indent=2))
    print(min(best.items(),key=lambda r:r[1]),max(best.items(),key=lambda r:r[1]))
if __name__=='__main__':main()
