import collections,hashlib,itertools,json,math
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()

def forward(text):
    matrix=sorted(text[i:]+text[:i] for i in range(len(text)))
    return [row[-1] for row in matrix],[i for i,row in enumerate(matrix) if row==text]

def inverse(last,primary):
    order=sorted(range(len(last)),key=lambda i:(last[i],i));lf=[0]*len(last)
    for k,i in enumerate(order):lf[i]=k
    text=[];i=primary
    for _ in last:text.append(last[i]);i=lf[i]
    text=text[::-1];column,primaries=forward(text)
    return dict(primary=primary,text=text,valid=column==last and primary in primaries)

def cycles(last):
    order=sorted(range(len(last)),key=lambda i:(last[i],i));lf=[0]*len(last)
    for k,i in enumerate(order):lf[i]=k
    unused=set(range(len(last)));result=[]
    while unused:
        start=min(unused);path=[];i=start
        while i in unused:unused.remove(i);path.append(i);i=lf[i]
        assert i==start;result.append(path)
    return lf,result

controls=0
for n in range(1,7):
    for text in itertools.product(range(2),repeat=n):
        last,_=forward(list(text))
        for primary in range(n):assert inverse(last,primary)['valid'];controls+=1
assert not any(inverse([0,1],i)['valid'] for i in range(2))
periodic=[]
for text in [[0]*6,[0,1,2]*2]:
    last,_=forward(text);assert all(inverse(last,i)['valid'] for i in range(6))
    periodic.append(dict(text=text,last=last,lf_cycles=cycles(last)[1]))
raw=(ROOT/'data/corpus.json').read_bytes();corpus=json.loads(raw);rows=corpus['full']
assert sha(raw)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
assert sum(map(len,rows.values()))==1036
names=corpus['names'];headers=[rows[n][0] for n in names]
digits=[(v//25,v//5%5,v%5) for v in headers]
rotations=[]
for start in range(9):
    order=list(range(start,9))+list(range(start))
    if all(digits[a][0]==digits[b][1]+1 for a,b in zip(order,order[1:])):rotations.append(order)
assert len(rotations)==1;order=rotations[0]
records=[]
for swapped in (False,True):
    values=headers[:]
    if swapped:values[3],values[7]=values[7],values[3]
    assert all(v//5==h//5 for v,h in zip(values,headers))
    last=[values[i]%5 for i in order];lf,cs=cycles(last)
    records.append(dict(candidate='swapped_W2_W4' if swapped else 'observed',headers=values,last=last,lf=lf,cycles=cs,
                        multiset_count_gcd=math.gcd(*collections.Counter(last).values()),primaries=[inverse(last,i) for i in range(9)]))
dependencies={}
for relative in ['experiments/factoradic_source/RESULTS.md','experiments/marker_trail/result.json']:
    dependencies[relative]=sha((ROOT/relative).read_bytes())
result=dict(corpus_sha256=sha(raw),code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((P/'PLAN.md').read_bytes()),
            dependencies=dependencies,binary_control_primary_checks=controls,periodic_controls=periodic,names=names,order=order,records=records,
            interpretation='Retrospective text-free format condition on two prior candidates and fixed prior trail; no independent authorship evidence, significance or body-language consequence.')
(P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps([dict(candidate=r['candidate'],last=r['last'],cycle_lengths=list(map(len,r['cycles'])),valid_primaries=[p['primary'] for p in r['primaries'] if p['valid']]) for r in records],indent=2))
