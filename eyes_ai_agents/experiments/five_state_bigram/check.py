import hashlib,importlib.util,itertools,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
AUDITOR=ROOT/'experiments/five_state_raw/check.py'
sp=importlib.util.spec_from_file_location('independent_key_audit',AUDITOR);audit=importlib.util.module_from_spec(sp);sp.loader.exec_module(audit)
inputs=json.loads((ROOT/'experiments/five_state_raw/covered_inputs.json').read_bytes());r=json.loads((HERE/'result.json').read_bytes())
for p,h in r['hashes'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p
assert inputs['actual']['full']==json.loads((ROOT/'data/corpus.json').read_bytes())['full']
assert sum(map(len,inputs['actual']['full'].values()))==1036
tiny=functions=0
for table in itertools.product(range(-1,5),repeat=5):
    if all(x==-1 for x in table) or any(x>=0 and table[x]!=-1 for x in table):continue
    functions+=1
    for mask in range(1,31):
        by_source=any(t>=0 and mask>>t&1 for t in table)
        exits={t for t in table if t>=0};by_support=any(t in exits and mask>>t&1 for t in range(5))
        assert bool(by_source)==bool(by_support);tiny+=1
assert functions==195 and tiny==r['tiny_cases']==5850
for name in ['source0','source1']:
    key=inputs[name]['key'];assert audit.verify_key(inputs[name]['full'],key,inputs[name]['codes'])==1036
    read=key['readout'];moves=key['permutations']
    for row in inputs[name]['full'].values():
        for c,d in zip(row,row[1:]):
            exits={moves[p][s] for s in range(5) for p,x in enumerate(read[s]) if x==c}
            assert any(d in read[t] for t in exits)
receipts=[]
for rec in r['records']:
    name=rec['name'];log=(HERE/(name+'.log')).read_text();assert 'num_search_workers: 16' in log and 'max_time_in_seconds: 90' in log
    started=re.search(r'Starting search at ([0-9.]+)s with 16 workers',log);assert started
    assert 'status: '+rec['status'] in log and 'solution_hint' not in (HERE/(name+'.pbtxt')).read_text()
    pairs={(c,d) for row in inputs[name]['full'].values() for c,d in zip(row,row[1:])};assert len(pairs)==rec['bigram_types']
    if rec['status'] in ['OPTIMAL','FEASIBLE']:
        assert audit.verify_key(inputs[name]['full'],rec['key'],rec['codes'])==1036
        assert len(rec['edges'])==185
        for s,c,t in rec['edges']:
            p=rec['key']['readout'][s].index(c);assert rec['key']['permutations'][p][s]==t
    receipts.append(dict(name=name,status=rec['status'],seconds=rec['elapsed'],search_started_seconds=float(started[1]),branches=rec['branches'],conflicts=rec['conflicts']))
names={rec['name'] for rec in r['records']}
if names&{'actual','control'}:assert all(next(rec for rec in r['records'] if rec['name']==n)['status'] in ['OPTIMAL','FEASIBLE'] for n in ['source0','source1'])
out=dict(status='PASS',tiny_functions=functions,tiny_cases=tiny,receipts=receipts,actual_fitted='actual' in names,
         result_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),checker_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
         reused_key_checker_sha256=hashlib.sha256(AUDITOR.read_bytes()).hexdigest())
(HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
