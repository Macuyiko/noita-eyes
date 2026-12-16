import hashlib,itertools,json,math
from collections import Counter
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
o=json.loads((P/'result.json').read_text());full=json.loads((R/'data/corpus.json').read_text())['full']
for key,path in [('corpus_sha256',R/'data/corpus.json'),('code_sha256',P/'check.py'),('plan_sha256',P/'PLAN.md')]:assert hashlib.sha256(path.read_bytes()).hexdigest()==o[key]

def direct(order):
    values=[v for n in order for v in full[n]]
    z=[i for i,v in enumerate(values)if v==0]
    lengths=[]
    for i,start in enumerate(z):
        end=z[(i+1)%len(z)]
        lengths.append(end-start if end>start else len(values)-start+end)
    return lengths
for item in list(o['named'].values())+[o['first_zero_removed_witness']]:assert direct(item['order'])==item['gaps']
interiors=[x-1 for x in direct(list(full))]
assert interiors==[98,148,269,85,208,222]
assert all(269%d for d in range(2,math.isqrt(269)+1))
# Independent smaller enumeration: even zero-free pieces do not affect parity.
bearers=[n for n in full if 0 in full[n]]
odd_free=[n for n in full if 0 not in full[n]and len(full[n])%2]
even_free=[n for n in full if 0 not in full[n]and not len(full[n])%2]
assert odd_free==['E4'] and even_free==['W2','E5']
anchor=bearers[0];other=bearers[1:]+odd_free
hist=Counter()
for order in itertools.permutations(other):hist[sum(d%2 for d in direct([anchor]+list(order)))]+=1
# Each 7-piece circle has7*8 insertions of two distinguished even pieces,
# then9 linear rotations. No rotation is an independent replication.
lift=7*8*9
assert {str(k):v*lift for k,v in hist.items()}==o['odd_gap_histogram']
assert sum(hist.values())==720 and o['zero_removed_even_orders']==24192
assert o['zero_included_even_orders']==0
# Invariant odd-tail minus odd-head count is3 for every reversal mask.
for row in o['reversal_bounds']:
    arrays=[full[n][::-1]if n in row['reversed']else full[n]for n in bearers]
    head=sum(a.index(0)%2 for a in arrays)
    tail=sum((len(a)-a.index(0))%2 for a in arrays)
    assert (head,tail)==(row['head_odd'],row['tail_odd'])
    assert row['tail_odd']-row['head_odd']==3 and row['odd_free']==1 and row['minimum_odd_gaps']==2
assert o['body_only_total']==sum(len(x)-1 for x in full.values())==1027
assert o['body_only_zero_removed_total']==1021
report=dict(status='PASS',scope='Direct flattened witness/named orders; independent720-circle enumeration and504 lifts; 64 reversal-invariant bounds; body-only total parity; source-comment269 primality check',
    canonical_interior_lengths=interiors,result_sha256=hashlib.sha256((P/'result.json').read_bytes()).hexdigest(),
    audit_code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
(P/'audit.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
