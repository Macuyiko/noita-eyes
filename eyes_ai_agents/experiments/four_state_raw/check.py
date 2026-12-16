from collections import Counter
import hashlib,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
inp=json.loads((HERE/'inputs.json').read_bytes());r=json.loads((HERE/'result.json').read_bytes())
for p,h in r['hashes'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p
assert inp['actual']['full']==json.loads((ROOT/'data/corpus.json').read_bytes())['full']
assert sum(map(len,inp['actual']['full'].values()))==1036

def check(rows,key,codes=None):
    read=key['readout'];perms=key['permutations']
    assert len(read)==4 and len(perms)==37
    assert all(len(row)==len(set(row))==37 and all(0<=c<83 for c in row) for row in read)
    assert all(sorted(p)==[0,1,2,3] for p in perms)
    # Exhaustive all valid adjacent inputs, irrespective of actual text.
    for s in range(4):
        for p in range(37):
            assert all(read[s][p]!=read[perms[p][s]][q] for q in range(37))
    inv=[[p.index(s) for s in range(4)] for p in perms];count=0
    for name,row in rows.items():
        s=0;decoded=[];states=[s]
        for c in row:
            choices=[p for p in range(37) if read[s][p]==c];assert len(choices)==1
            p=choices[0];decoded.append(p);s=perms[p][s];states.append(s)
        if codes is not None:assert decoded==codes[name]
        for i in range(len(row)-1,-1,-1):
            s=inv[decoded[i]][s];assert s==states[i] and read[s][decoded[i]]==row[i]
        assert s==0;count+=len(row)
    return count

for name in ['source0','source1']:
    assert check(inp[name]['full'],inp[name]['key'],inp[name]['codes'])==1036
    assert {c for row in inp[name]['full'].values() for c in row}==set(range(83))

control=json.loads((ROOT/'experiments/anchor_conditioned_isomorphs/controls.json').read_bytes())[0]
assert control['full']==inp['control']['full'] and control['seed']==759000
for name,row in inp['actual']['full'].items():
    c=inp['control']['full'][name]
    assert Counter(c)==Counter(row) and Counter(zip(c,c[1:]))==Counter(zip(row,row[1:]))
    assert c[:4]==row[:4] and c[-1]==row[-1]
receipts=[]
for rec in r['records']:
    log=(HERE/(rec['name']+'.log')).read_text();assert 'num_search_workers: 16' in log
    started=re.search(r'Starting search at ([0-9.]+)s with 16 workers',log);assert started
    assert 'status: '+rec['status'] in log
    if rec['status'] in ['OPTIMAL','FEASIBLE']:
        assert check(inp[rec['name']]['full'],rec['key'],rec['codes'])==1036
        edges=rec['edges'];assert len(edges)==148 and len({(s,c) for s,c,t in edges})==148
        for s,c,t in edges:
            p=rec['key']['readout'][s].index(c);assert rec['key']['permutations'][p][s]==t
    receipts.append(dict(name=rec['name'],status=rec['status'],search_started=float(started[1]),
                         seconds=rec['elapsed'],branches=rec['branches'],conflicts=rec['conflicts']))
out=dict(status='PASS',receipts=receipts,native_infeasibility_independently_certified=False,
    result_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),checker_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
(HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
