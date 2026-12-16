import hashlib,itertools,json,math,random
from pathlib import Path
base=Path(__file__).resolve().parent
raw=(base/'entry_deck_agreement.json').read_bytes();record=json.loads(raw)
def decks(seed):
    r=[seed]
    for _ in range(30):r.append(r[-1]*16807%2147483647)
    r+=r[:3]
    for i in range(34,344+9*82):r.append((r[i-31]+r[i-3])%2**32)
    draws=iter(x//2 for x in r[344:]);out=[]
    for _ in range(9):
        a=list(range(83))
        for j in range(82,0,-1):
            k=next(draws)%(j+1);a[j],a[k]=a[k],a[j]
        out.append(a)
    return out
def compatible(ds,ids,labels):
    n=len(ds[0])
    # Choose the cuts by directly aligning the first label, then check every other label.
    for c in labels[1:]:
        if len({(ds[i].index(c)-ds[i].index(labels[0]))%n for i in ids})!=1:return False
    return True
def direct(ds):
    n=len(ds[0]);left=[0,1,2];right=[6,7,8]
    two=False
    for a,b in itertools.combinations(range(n),2):
        if not (compatible(ds,left,[a,b]) and compatible(ds,right,[a,b])):continue
        two=True
        extra=set(range(n))-{a,b}
        x=[v for v in extra if compatible(ds,left,[a,v])]
        y=[v for v in extra if compatible(ds,right,[a,v])]
        if any(c!=d for c,d in itertools.product(x,y)):return 3
    return 2 if two else 1
for s in record['paired']['positiveSeeds']:assert direct(decks(s))==2
for i in range(30):
    s=record['starts'][0]+i
    assert (direct(decks(s))>=2)==(s in record['paired']['positiveSeeds'])
# Two independent triplets with free cuts of different group base permutations.
rng=random.Random(1481);ds=[]
for group in [range(3),range(3),range(3)]:
    a=list(range(11));rng.shuffle(a)
    for k in group:ds.append(a[k:]+a[:k])
assert direct(ds)==3
out={'receiptSHA256':hashlib.sha256(raw).hexdigest(),'independentlyReplayedPositiveSeeds':90,'otherSeeds':30,'idealSingleTripleUnionBounds':{k:min(1,83**2*math.comb(83,k)/math.perm(83,k)**2) for k in [4,5,18,20]}}
print(out)
(base/'entry_deck_agreement_audit.json').write_text(json.dumps(out,indent=2))
