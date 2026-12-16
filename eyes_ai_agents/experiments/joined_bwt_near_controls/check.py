from pathlib import Path
from fractions import Fraction
import collections,hashlib,json,random

P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((P/'result.json').read_text())
for name,digest in r['hashes'].items():assert sha(R/name)==digest
rows=json.loads((R/'data/corpus.json').read_text())['full'];assert sum(map(len,rows.values()))==1036
prior=json.loads((P.parent/'joined_bwt_gate/result.json').read_text())
anchors=sorted({row[0] for row in rows.values()}|{66,5});assert anchors==r['anchors']
free=[v for v in range(83) if v not in anchors]
freq=collections.Counter(v for row in rows.values() for v in row)
classes=collections.defaultdict(list)
for v in free:classes[freq[v]].append(v)
columns=[]
for rec in prior['actual']:columns.append([v for n in rec['order'] for v in rows[n][rec['h']:]])

def evaluate(columns):
    result=[]
    for column in columns:
        order=sorted(range(len(column)),key=lambda i:(column[i],i))
        lf=[None]*len(column)
        for rank,source in enumerate(order):lf[source]=rank
        unseen=set(range(len(column)));lengths=[]
        while unseen:
            start=min(unseen);at=start;length=0
            while at in unseen:unseen.remove(at);length+=1;at=lf[at]
            assert at==start;lengths.append(length)
        lengths.sort(reverse=True)
        result.append(dict(n=len(column),lengths=lengths,deficit=len(column)-max(lengths)))
    scores=[Fraction(v['deficit'],v['n']) for v in result];minimum=min(scores)
    return dict(columns=result,best=[minimum.numerator,minimum.denominator],selected=[i for i,x in enumerate(scores) if x==minimum])

for plant in prior['plants']:assert evaluate([plant['last']])['best']==[0,1]
assert evaluate([r['calibration']['near']])['best']==[1,6]
assert evaluate([[0,1]])['best']==[1,2]
actual=evaluate(columns);assert actual==r['actual'] and actual['best']==[1,1027]
summary={};keyhashes={}
for name,entry in r['ensembles'].items():
    assert len(entry['controls'])==1024;values=[];unique=set()
    groups=[free] if name=='A' else [classes[k] for k in sorted(classes)]
    base=316000 if name=='A' else 317000
    for i,control in enumerate(entry['controls']):
        seed=base+i;assert control['seed']==seed;rng=random.Random(seed);q=list(range(83))
        for group in groups:
            copied=group[:];rng.shuffle(copied)
            for x,y in zip(group,copied):q[x]=y
        assert q==control['rename'] and sorted(q)==list(range(83))
        assert all(q[x]==x for x in anchors);unique.add(tuple(q))
        changed={n:[q[v] for v in row] for n,row in rows.items()}
        assert all(changed[n][0]==row[0] and changed[n][1:3]==row[1:3] for n,row in rows.items())
        if name=='B':
            assert collections.Counter(v for row in changed.values() for v in row)==freq
            assert collections.Counter(v for row in changed.values() for v in row[1:])==collections.Counter(v for row in rows.values() for v in row[1:])
        assembled=[[v for n in rec['order'] for v in changed[n][rec['h']:]] for rec in prior['actual']]
        got=evaluate(assembled);assert got==control['result'];values.append(Fraction(*got['best']))
    target=Fraction(*actual['best'])
    rank=dict(better=sum(v<target for v in values),tie=sum(v==target for v in values),worse=sum(v>target for v in values))
    assert rank==entry['rank'] and len(unique)==entry['unique_permutations']
    keybytes=json.dumps([c['rename'] for c in entry['controls']],separators=(',',':')).encode()
    keyhashes[name]=hashlib.sha256(keybytes).hexdigest();summary[name]=rank
    print(name,rank,flush=True)
receipt=dict(status='PASS',summary=summary,control_key_array_sha256=keyhashes,control_columns=8192,
             result_sha256=sha(P/'result.json'),checker_sha256=sha(Path(__file__)),
             limits='Post-observation metric, same four-way selection; no historical search correction, repair, decryption or significance claim.')
(P/'check.json').write_text(json.dumps(receipt,indent=2)+'\n')
