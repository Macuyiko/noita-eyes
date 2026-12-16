from collections import Counter
import hashlib,itertools,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
body='--body' in sys.argv;tag='body' if body else 'cap_free'
r=json.loads((HERE/(tag+'_proof_result.json')).read_bytes())
for p,h in r['hashes'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p
inp=json.loads((HERE/'inputs.json').read_bytes())
rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert rows==inp['actual']['full'] and sum(map(len,rows.values()))==1036
if body:rows={name:row[1:] for name,row in rows.items()}
domains=[frozenset(s for s in range(4) if mask>>s&1) for mask in range(1,15)]
assert len(set(domains))==14 and all(0<len(d)<4 for d in domains)
pairs=sorted({(row[i],row[i+1]) for row in rows.values() for i in range(len(row)-1)})
assert set(pairs)=={(row[i],row[i+1]) for row in inp['control']['full'].values() for i in range(1 if body else 0,len(row)-1)}
clauses=[]
for c in range(83):
    clauses.append(tuple(14*c+i+1 for i in range(14)))
    clauses += [(-14*c-i-1,-14*c-j-1) for i,j in itertools.combinations(range(14),2)]
for x,y in pairs:
    for i,Dx in enumerate(domains):
        for j,Dy in enumerate(domains):
            if Dy.issubset(Dx):clauses.append((-14*x-i-1,-14*y-j-1))
lines=(HERE/(tag+'.cnf')).read_text().splitlines();assert lines[0]==f'p cnf 1162 {len(clauses)}'
got=[]
for line in lines[1:]:
    values=list(map(int,line.split()));assert values.pop()==0 and all(0<abs(x)<=1162 for x in values);got.append(tuple(values))
assert Counter(got)==Counter(clauses)
for name in ['source0','source1']:
    read=inp[name]['key']['readout'];D={c:frozenset(s for s in range(4) if c in read[s]) for c in range(83)}
    assert all(x in domains for x in D.values())
    assert all(D[y]-D[x] for row in inp[name]['full'].values() for x,y in zip(row,row[1:]))
rec=r['record'];assert rec['status'] is False and rec['verified'] and rec['check_exit']==0
assert 's VERIFIED' in (HERE/(tag+'_proof_check.log')).read_text()
count=0;empty=False
with (HERE/(tag+'.drup')).open() as f:
    for line in f:
        count+=1
        if line.strip()=='0':empty=True
assert empty and count==rec['proof_lines']
out=dict(status='PASS',cnf_independently_regenerated=True,proof_verified_by_pinned_drat_trim=True,
    input_symbols=sum(map(len,rows.values())),loaded_corpus_symbols=1036,first_symbols_excluded=body,
    directed_bigrams=len(pairs),states=4,domains=14,variables=1162,clauses=len(clauses),proof_lines=count,
    alphabet_cap_used=False,plaintext_equalities_used=False,common_reset_used=False,
    model_premise='deterministic locally decodable state machine with universal avoidance of adjacent identical outputs',
    result_sha256=hashlib.sha256((HERE/(tag+'_proof_result.json')).read_bytes()).hexdigest(),
    checker_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
(HERE/(tag+'_audit.json')).write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
