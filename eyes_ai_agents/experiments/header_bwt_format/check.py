"""Matrix inverse, direct rotation validity and stable-count LF audit."""
import collections,hashlib,itertools,json,math
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=(P/'result.json').read_bytes();r=json.loads(raw)
cb=(ROOT/'data/corpus.json').read_bytes();corpus=json.loads(cb)
assert sha(cb)==r['corpus_sha256'] and sum(map(len,corpus['full'].values()))==1036
assert sha((P/'run.py').read_bytes())==r['code_sha256']
assert sha((P/'PLAN.md').read_bytes())==r['plan_sha256']
for path,digest in r['dependencies'].items():assert sha((ROOT/path).read_bytes())==digest
factorbytes=(ROOT/'experiments/factoradic_source/results/report.json').read_bytes();factor=json.loads(factorbytes)
assert factor['counts']['full']==2
assert {tuple(s['signature']['ranks']) for s in factor['survivors']}=={tuple(x['headers']) for x in r['records']}
headers=[corpus['full'][n][0] for n in r['names']];assert headers==r['records'][0]['headers']
valid_rotations=[]
for start in range(9):
    order=list(range(start,9))+list(range(start))
    if all(headers[a]//25==headers[b]//5%5+1 for a,b in zip(order,order[1:])):valid_rotations.append(order)
assert valid_rotations==[r['order']]

def forward(text):
    matrix=sorted([text[j:]+text[:j] for j in range(len(text))])
    return [row[-1] for row in matrix],matrix

def matrix_validity(last):
    matrix=[[] for _ in last]
    for _ in last:matrix=sorted([[symbol]+row for symbol,row in zip(last,matrix)])
    result=[]
    for primary,text in enumerate(matrix):
        col,sorted_rows=forward(text)
        result.append((col==last and sorted_rows[primary]==text,text))
    return result

checks=0
for n in range(1,7):
    for word in itertools.product(range(2),repeat=n):
        last,_=forward(list(word));v=matrix_validity(last);assert all(valid for valid,_ in v);checks+=len(v)
assert checks==r['binary_control_primary_checks']==642
assert not any(valid for valid,_ in matrix_validity([0,1]))
for control in r['periodic_controls']:
    last,_=forward(control['text']);assert last==control['last']
    assert len(control['lf_cycles'])>1 and all(valid for valid,_ in matrix_validity(last))

for rec in r['records']:
    assert all(a//5==b//5 for a,b in zip(headers,rec['headers']))
    last=[rec['headers'][i]%5 for i in r['order']];assert last==rec['last']
    counts=collections.Counter(last);assert math.gcd(*counts.values())==rec['multiset_count_gcd']==1
    seen=collections.Counter();lf=[]
    for x in last:
        lf.append(sum(n for c,n in counts.items() if c<x)+seen[x]);seen[x]+=1
    assert lf==rec['lf'];flat=[i for c in rec['cycles'] for i in c]
    assert sorted(flat)==list(range(9))
    for c in rec['cycles']:assert all(lf[a]==b for a,b in zip(c,c[1:]+c[:1]))
    independent=matrix_validity(last)
    for i,p in enumerate(rec['primaries']):
        assert p['primary']==i and p['valid']==independent[i][0]
        if p['valid']:assert p['text']==independent[i][1]
assert all(p['valid'] for p in r['records'][0]['primaries'])
assert not any(p['valid'] for p in r['records'][1]['primaries'])
receipt=dict(result_sha256=sha(raw),checker_sha256=sha(Path(__file__).read_bytes()),
             factoradic_report_sha256=sha(factorbytes),
             verified='Two candidates equal saved N97survivors, no new N97enumeration; source trail rotation; all18actual matrix-inverse/forward validity checks and642binary positives/periodic duplicates/invalid01; direct LF cycles and hashes.')
(P/'check_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
