import hashlib,itertools,json
from collections import Counter
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def gaps(order,arrays):
    starts=[];offset=0
    for name in order:
        a=arrays[name]
        starts.extend(offset+i for i,x in enumerate(a)if x==0)
        offset+=len(a)
    return [b-a for a,b in zip(starts,starts[1:]+[starts[0]+offset])]

assert gaps(['a','b'],{'a':[0,1,2],'b':[3,0,4]})==[4,2]
assert gaps(['a','b'],{'a':[0,1,2,3],'b':[1,0,2,3]})==[5,3]
corpus=json.loads((R/'data/corpus.json').read_text());full=corpus['full'];names=corpus['names']
assert sum(map(len,full.values()))==1036 and all(full[n][0]!=0 for n in names)
zeroes={n:[i for i,x in enumerate(full[n])if x==0]for n in names}
assert sum(map(len,zeroes.values()))==6 and all(len(v)<=1 for v in zeroes.values())
hist=Counter();first_excluded=None;first_included=None;total=0
control={n:[17*x%83 for x in full[n]]for n in names}
# Compact source metadata avoids reconstructing 1036-cell streams for every order.
meta={n:(len(full[n]),zeroes[n])for n in names}
control_meta={n:(len(control[n]),[i for i,x in enumerate(control[n])if x==0])for n in names}
def compact(order,metadata):
    positions=[];offset=0
    for n in order:
        length,z=metadata[n]
        if z:positions.append(offset+z[0])
        offset+=length
    return [(positions[(i+1)%len(positions)]-v)%offset for i,v in enumerate(positions)]
for order in itertools.permutations(names):
    d=compact(order,meta);c=compact(order,control_meta);assert c==d
    odd=sum(x%2 for x in d);hist[odd]+=1;total+=1
    if odd==0 and first_included is None:first_included=dict(order=order,gaps=d)
    if odd==6 and first_excluded is None:first_excluded=dict(order=order,gaps=d,interior_lengths=[x-1 for x in d])
assert total==362880
named={
    'canonical':names,
    'east_then_west_outward':['E1','E2','E3','E4','E5','W1','W2','W3','W4'],
    'east_outward_west_inward':['E1','E2','E3','E4','E5','W4','W3','W2','W1'],
}
named={k:dict(order=v,gaps=gaps(v,full))for k,v in named.items()}
bearers=[n for n in names if zeroes[n]]
reversal_bounds=[]
for reverse in itertools.product([False,True],repeat=6):
    head_odd=tail_odd=0
    for n,rev in zip(bearers,reverse):
        length=len(full[n]);z=zeroes[n][0]
        if rev:z=length-1-z
        head_odd+=z%2;tail_odd+=(length-z)%2
    zero_free_odd=sum(len(full[n])%2 for n in names if not zeroes[n])
    lower=max(0,abs(tail_odd-head_odd)-zero_free_odd)
    reversal_bounds.append(dict(reversed=[n for n,v in zip(bearers,reverse)if v],head_odd=head_odd,tail_odd=tail_odd,odd_free=zero_free_odd,minimum_odd_gaps=lower))
assert min(x['minimum_odd_gaps']for x in reversal_bounds)==2
for item in list(named.values())+[first_excluded]:
    if item is None:continue
    order=list(item['order']);assert gaps(order,full)==item['gaps']
    for shift in range(9):
        rotated=gaps(order[shift:]+order[:shift],full)
        assert sorted(rotated)==sorted(item['gaps'])
out=dict(corpus_sha256=sha(R/'data/corpus.json'),code_sha256=sha(Path(__file__)),plan_sha256=sha(P/'PLAN.md'),
    coordinates='zero-based header-inclusive; gaps between marker positions; interiors remove one endpoint zero',
    key='no key; ordering witness is selected compatibility only',zero_positions=zeroes,total_orders=total,
    odd_gap_histogram=dict(hist),zero_included_even_orders=hist[0],zero_removed_even_orders=hist[6],
    first_zero_included_witness=first_included,first_zero_removed_witness=first_excluded,named=named,
    reversal_bounds=reversal_bounds,body_only_total=1036-9,body_only_zero_removed_total=1036-9-6,
    control_identical=True,preexposed=True)
(P/'result.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:out[k]for k in ['odd_gap_histogram','zero_included_even_orders','zero_removed_even_orders','first_zero_removed_witness','named','body_only_total','body_only_zero_removed_total']},indent=2))
