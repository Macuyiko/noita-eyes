import hashlib,itertools,json
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((P/'result.json').read_text())
dependencies=[R/'data/corpus.json',P/'run.py',P/'PLAN.md',P/'source/receipt.json']
for field,path in [('corpus_sha256',dependencies[0]),('code_sha256',dependencies[1]),('plan_sha256',dependencies[2])]:assert r[field]==sha(path)
for source in json.loads((P/'source/receipt.json').read_text())['files']:
    path=P/'source'/source['file'];assert path.stat().st_size==source['bytes'] and sha(path)==source['sha256'];dependencies.append(path)
c=json.loads((R/'data/corpus.json').read_text())['full'];assert sum(map(len,c.values()))==1036
assert list(c)==r['names']
triples=[]
for a in c.values():
    v=a[0];s=''
    for _ in range(3):s=str(v%5)+s;v//=5
    triples.append(tuple(map(int,s)))
assert [list(x) for x in triples]==r['digits']
def valid(order):return all(triples[i][0]==triples[j][1]+1 for i,j in zip(order,order[1:]))
expected=[p for p in itertools.permutations(range(9)) if valid(p)]
assert {tuple(x['order']) for x in r['trails']}==set(expected) and len(r['trails'])==len(expected)
starts={}
for entry in r['trails']:
    order=entry['order'];name=r['names'][order[0]];starts[name]=starts.get(name,0)+1
    last=''.join(str(triples[i][2]) for i in order);assert last==entry['last']
    rows=['']*9
    for _ in range(9):rows=sorted(last[i]+rows[i] for i in range(9))
    # Invalid last columns need not make matrix and finite LF outputs equal.
    # Check the declared LF output separately with occurrence-labelled lookup.
    tagged=[];counts={}
    for ch in last:
        tagged.append((ch,counts.get(ch,0)));counts[ch]=counts.get(ch,0)+1
    first={item:i for i,item in enumerate(sorted(tagged))}
    row=0;seen=set();out=[]
    for _ in last:seen.add(row);out.append(last[row]);row=first[tagged[row]]
    restored=''.join(reversed(out));assert restored==entry['restored']
    assert (len(seen)==9 and row==0)==entry['single']
    # Actual cyclic rotation table roundtrip distinguishes valid single-cycle
    # last columns from matrix inversions that only reconstruct a short orbit.
    rotation_table=sorted(restored[i:]+restored[:i] for i in range(9))
    single=len(set(rotation_table))==9 and ''.join(x[-1] for x in rotation_table)==last
    assert single==entry['single']
    if single:assert rows[0]==restored
    values=[int(restored[i:i+3],5) for i in range(0,9,3)]
    display=''.join(chr(x+32) for x in values) if single and max(values)<=82 else None
    assert display==entry['display']
assert starts==r['starts']
assert sum(x['last']==r['chosen']['last'] for x in r['trails'])==r['same_last_count']
assert sum(x['display']=='!Fi' for x in r['trails'])==r['exact_Fi']
for entry in r['rotations']:
    i=entry['start'];order=list(range(i,9))+list(range(i))
    assert entry['order']==order and entry['valid']==valid(order)
    assert entry['links']==[triples[a][0]==triples[b][1]+1 for a,b in zip(order,order[1:])]
chosen=[x for x in r['rotations'] if x['valid']];assert len(chosen)==1
assert r['chosen']==next(x for x in r['trails'] if x['order']==chosen[0]['order'])
receipt=dict(status='PASS',checker_sha256=sha(Path(__file__)),result_sha256=sha(P/'result.json'),dependencies={str(p.relative_to(R)):sha(p) for p in dependencies},trails=len(expected),valid_rotations=len(chosen),exact_Fi=r['exact_Fi'])
(P/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
