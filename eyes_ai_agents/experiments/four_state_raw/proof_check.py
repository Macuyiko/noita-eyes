from collections import Counter
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
r=json.loads((HERE/'proof_result.json').read_bytes())
for p,h in r['hashes'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p
inp=json.loads((HERE/'inputs.json').read_bytes())
receipts=[]
for rec in r['records']:
    name=rec['name'];rows=inp[name]['full'];pairs=sorted({(x,y) for row in rows.values() for x,y in zip(row,row[1:])})
    expected=[];aid=lambda s,c:83*s+c+1
    for c in range(83):expected += [[aid(s,c) for s in range(4)],[-aid(s,c) for s in range(4)]]
    for i,(x,y) in enumerate(pairs):
        bs=[333+4*i+s for s in range(4)]
        for s,b in enumerate(bs):expected += [[-b,aid(s,y)],[-b,-aid(s,x)]]
        expected.append(bs)
    def threshold(s,i,j):return 333+4*len(pairs)+s*84*38+i*38+j-1
    for s in range(4):
        expected += [[-threshold(s,0,j)] for j in range(1,39)]
        for i in range(1,84):
            for j in range(1,39):
                expected.append([-threshold(s,i-1,j),threshold(s,i,j)])
                clause=[-aid(s,i-1),threshold(s,i,j)]
                if j>1:clause.insert(1,-threshold(s,i-1,j-1))
                expected.append(clause)
        expected.append([-threshold(s,83,38)])
    text=(HERE/(name+'_domains.cnf')).read_text().splitlines();top=332+4*len(pairs)+4*84*38
    assert text[0]==f'p cnf {top} {len(expected)}'
    actual=[]
    for line in text[1:]:
        vs=list(map(int,line.split()));assert vs.pop()==0 and all(0<abs(v)<=top for v in vs);actual.append(vs)
    assert Counter(map(tuple,actual))==Counter(map(tuple,expected))
    # Construct exact threshold assignments from both independent physical keys.
    for sn in ['source0','source1']:
        source_rows=inp[sn]['full'];source_pairs={(x,y) for row in source_rows.values() for x,y in zip(row,row[1:])}
        read=inp[sn]['key']['readout']
        assert all(any(y in read[s] and x not in read[s] for s in range(4)) for x,y in source_pairs)
        assert all(len(set(row))<=37 for row in read)
    if rec['status'] is False:
        log=(HERE/(name+'_proof_check.log')).read_text();assert rec['verified'] and rec['check_exit']==0 and 's VERIFIED' in log
        proof=(HERE/(name+'_domains.drup')).read_text().splitlines();assert any(line.strip()=='0' for line in proof)
    receipts.append(dict(name=name,cnf_regenerated=True,status=rec['status'],verified=rec.get('verified',False),variables=top,clauses=len(expected)))
# Elementary independent counter check over small sizes, including impossible
# bounds. Reachability under the one-sided rules exactly equals count>=j.
tiny=0
for n in range(1,9):
    for mask in range(1<<n):
        for bound in range(n+1):
            prev=[False]*(bound+1)
            for i in range(n):
                x=bool(mask>>i&1)
                prev=[prev[j] or (x and (j==0 or prev[j-1])) for j in range(bound+1)]
            assert prev[bound]==(mask.bit_count()>bound);tiny+=1
out=dict(status='PASS',receipts=receipts,tiny_counter_cases=tiny,
         result_sha256=hashlib.sha256((HERE/'proof_result.json').read_bytes()).hexdigest(),
         checker_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
(HERE/'proof_audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
