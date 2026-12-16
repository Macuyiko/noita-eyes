from fractions import Fraction
from functools import lru_cache
import hashlib,itertools,json,random
from pathlib import Path
from model import digest,enumerate_pools,phase,status
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def residues(sequence,size):
    allowed=set(range(size));last={}
    for j,c in enumerate(sequence):
        if c in last:
            i=last[c]
            if j-i<size:allowed&={b%size for b in range(i+1,j+1)}
        last[c]=j
    return allowed
def main():
    words=0;subsets=0;heredity=0
    for n in range(1,6):
        for word in itertools.product(range(n),repeat=6):
            brute={}
            for bits in range(1,1<<n):
                pool=[c for c in range(n) if bits&(1<<c)];sequence=[c for c in word if c in pool];allowed=residues(sequence,len(pool));actual=phase(sequence,len(pool));assert (actual is not None)==bool(allowed)
                if actual is not None:assert actual==min(allowed);brute[bits]=pool
                subsets+=1
            for bits in brute:
                for c in range(n):
                    if bits&(1<<c) and bits!=(1<<c):assert bits^(1<<c) in brute;heredity+=1
            result=enumerate_pools([list(word)],list(range(n)),time_cap=None);assert result['complete'];observed={sum(1<<c for c in rec['pool']) for rec in result['nodes'] if rec['valid']};assert observed==set(brute)
            @lru_cache(None)
            def minimum(mask):
                if not mask:return 0
                first=mask&-mask;return 1+min(minimum(mask^pool) for pool in brute if pool&first and pool&mask==pool)
            optimal=minimum((1<<n)-1);num,den=result['dual_fraction'];assert Fraction(num,den)<=optimal;words+=1
    binary=0
    for length in range(13):
        for word in itertools.product([0,1],repeat=length):
            running=[0]
            for c in word:running.append(running[-1]+(1 if c==0 else -1))
            assert (phase(list(word),2) is not None)==(max(running)-min(running)<=2);binary+=1
    # Pair validity alone is insufficient for larger bags.
    witness=[0,0,1,1,2,2];assert all(status([witness],list(pair))[0] for pair in itertools.combinations(range(3),2)) and not status([witness],[0,1,2])[0]
    for cap in [0,1]:
        partial=enumerate_pools([witness],list(range(3)),node_cap=cap,time_cap=None);assert not partial['complete'] and partial['maxima'] is None and partial['dual_fraction'] is None and partial['integer_lower_bound'] is None
    print('Tiny words',words,'subset predicates',subsets,'binary',binary,flush=True)
    data=json.loads((ROOT/'data/corpus.json').read_text());names=data['names'];actual=[data['full'][n] for n in names];rng=random.Random(120001);plants=[];checked=0;doubles=0
    for policy in [0,1]:
        for index,k in enumerate([26,26,27,27,29,29,30,30]):
            cuts=[0]+sorted(rng.sample(range(1,83),k-1))+[83];sizes=[b-a for a,b in zip(cuts,cuts[1:])];labels=list(range(83));rng.shuffle(labels);pools=[];at=0
            for size in sizes:pools.append(labels[at:at+size]);at+=size
            inverse={c:j for j,p in enumerate(pools) for c in p};weights=sizes;raw=[];plain=[];traces=[];full=[]
            for old in actual:
                word=rng.choices(range(k),weights=weights,k=len(old)-policy);bags=[];history=[]
                for p in pools:
                    first=rng.sample(p,len(p));skip=rng.randrange(len(p));bags.append(first[skip:]);history.append(dict(initial_order=first,initial_skip=skip,refills=[]))
                row=[]
                for c in word:
                    if not bags[c]:bags[c]=rng.sample(pools[c],len(pools[c]));history[c]['refills'].append(bags[c].copy())
                    row.append(bags[c].pop(0))
                assert [inverse[c] for c in row]==word;doubles+=sum(a==b for a,b in zip(row,row[1:]));raw.append(row);plain.append(word);traces.append(history);full.append(([old[0]] if policy else [])+row)
            for pool in pools:
                assert status(raw,pool)[0]
                choices=list(itertools.chain.from_iterable(itertools.combinations(pool,r) for r in range(1,len(pool)+1))) if len(pool)<=8 else [tuple(c for c in pool if rng.randrange(2)) for _ in range(256)]
                for subset in choices:
                    if subset:assert status(raw,list(subset))[0];checked+=1
            plants.append(dict(policy=policy,index=index,k=k,pools=pools,plain=plain,raw_rows=raw,full_rows=full,round_traces=traces,key_sha256=digest(pools),carrier_retries=0))
    assert doubles>0
    report=dict(status='PASS_NECESSITY_ENUMERATION',tiny_words=words,subset_predicates=subsets,hereditary_removals=heredity,binary_words=binary,partial_cap_negatives=2,plant_cells=sum(sum(map(len,p['raw_rows'])) for p in plants),plant_true_subsets_checked=checked,synthetic_adjacent_duplicates=doubles,plants=plants,code={f:sha(HERE/f) for f in ['PROTOCOL.md','model.py','preflight.py']},corpus_sha256=sha(ROOT/'data/corpus.json'),scope='Tiny exhaustive enumeration/dual lowerbound and fullknownbag mechanics; not unknownkey/language recovery.')
    (HERE/'preflight.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='plants'},indent=2))
if __name__=='__main__':main()
