"""Independent flat-index permutation implementation and complete rescan."""
import hashlib,itertools,json
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
inp=json.loads((HERE/'inputs.json').read_bytes())
r=json.loads((HERE/'result.json').read_bytes())
for p,h in r['hashes'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p
actual=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
assert inp['datasets']['actual']==actual and sum(map(len,actual.values()))==1036
controls=json.loads((ROOT/'experiments/anchor_conditioned_isomorphs/controls.json').read_bytes())
for i in range(4):
    data=inp['datasets'][f'control{i}']
    assert data==controls[i]['full'] and controls[i]['seed']==759000+i
    for n,row in actual.items():
        assert Counter(row)==Counter(data[n])
        assert Counter(zip(row,row[1:]))==Counter(zip(data[n],data[n][1:]))

PERM={}
for n in range(1,138):
    for axes in itertools.permutations(range(3)):
        for mode in ('unmix','mix'):
            if mode=='mix':order=[3*i+a for a in axes for i in range(n)]
            else:
                stream=[3*i+a for i in range(n) for a in axes]
                order=[stream[a*n+i] for i in range(n) for a in range(3)]
            assert sorted(order)==list(range(3*n))
            inverse=[None]*(3*n)
            for i,j in enumerate(order):inverse[j]=i
            assert [order[inverse[i]] for i in range(3*n)]==list(range(3*n))
            PERM[n,axes,mode]=order

def apply(seq,p,axes,mode):
    flat=[]
    for value in seq:
        hi,rem=divmod(value,25);mid,lo=divmod(rem,5);flat.extend([hi,mid,lo])
    decoded=[]
    for begin in range(0,len(seq),p):
        n=min(p,len(seq)-begin);order=PERM[n,tuple(axes),mode]
        for i in range(0,3*n,3):
            v=0
            for j in order[i:i+3]:v=5*v+flat[3*begin+j]
            decoded.append(v)
    assert len(decoded)==len(seq)
    return decoded

assert len(inp['profiles'])==3288
receipts={}
for name,rows in inp['datasets'].items():
    scores=[];names=list(rows)
    for start,mode,axes,p in inp['profiles']:
        decoded=[apply(rows[n][start:],p,axes,mode) for n in names]
        train=set().union(*map(set,decoded[:6]));full=set().union(*map(set,decoded))
        scores.append([len(train),len(full),sum(c not in train for a in decoded[6:] for c in a)])
    assert scores==r['records'][name]['scores'],name
    trainbest=min(range(len(scores)),key=lambda i:scores[i][0])
    fullbest=min(range(len(scores)),key=lambda i:scores[i][1])
    assert trainbest==r['records'][name]['training_selected']
    assert fullbest==r['records'][name]['full_minimum']
    receipts[name]=dict(profiles=len(scores),minimum_full_support=scores[fullbest][1],
        selected_profile=inp['profiles'][trainbest],selected_result=scores[trainbest])
for n,plain in inp['plant_plaintext'].items():
    assert len(plain)==len(actual[n])
    assert apply(plain,13,(0,1,2),'mix')==inp['datasets']['plant'][n]
    assert apply(inp['datasets']['plant'][n],13,(0,1,2),'unmix')==plain
assert len(set(inp['plant_alphabet']))==37
assert receipts['plant']['minimum_full_support']==37
assert receipts['plant']['selected_result'][2]==0
assert all(receipts[n]['minimum_full_support']>37 for n in receipts if n!='plant')
out=dict(result_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
    checker_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    local_index_permutations=len(PERM),receipts=receipts,status='PASS')
(HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
