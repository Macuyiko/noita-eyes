"""Separate inverse-ownership compiler, set XOR elimination, physical oracles."""
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
spec=importlib.util.spec_from_file_location('n90_independent_compiler',ROOT/'experiments/bank_relations/check.py');B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def select(links,mask):return [link for i,link in enumerate(links) if mask>>i&1]

def parity(problem):
    basis={}
    for e in problem['equations']:
        columns={j for j,c in enumerate(e['coefficients']) if c%2};rhs=e['rhs']%2
        while columns:
            pivot=min(columns)
            if pivot not in basis:basis[pivot]=(columns,rhs);break
            old,b=basis[pivot];columns=columns.symmetric_difference(old);rhs=(rhs+b)%2
        else:
            if rhs:return True,len(basis)
    return False,len(basis)

def validate(problem,cert):
    if cert['status']=='STRUCTURAL':assert cert['witness'] in problem['structural'];return
    assert not problem['structural']
    inconsistent,rank=parity(problem)
    if cert['status']=='PARITY_NOT_CONTRADICTED':assert not inconsistent and rank==cert['parity_rank'];return
    assert cert['status']=='PARITY_CONTRADICTION' and inconsistent
    indices=cert['indices'];assert indices and len(indices)==len(set(indices)) and all(0<=j<len(problem['equations']) for j in indices)
    assert all(sum(problem['equations'][i]['coefficients'][j] for i in indices)%2==0 for j in range(len(problem['components'])))
    assert sum(problem['equations'][i]['rhs'] for i in indices)%2==1

def main():
    report=read(OUT/'report.json');data=read(OUT/'input.json');cal=read(OUT/'calibration.json')
    for f,h in report['hashes'].items():assert sha(HERE/f)==h
    assert sha(ROOT/'experiments/bank_relations/relations.py')==report['relation_kernel_sha256']
    assert sha(OUT/'calibration.json')==report['calibration_sha256'] and sha(OUT/'input.json')==report['input_sha256']
    corpus=ROOT/'data/corpus.json';assert sha(corpus)==data['corpus_sha256']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    full=read(corpus)['full'];names=['E1','W1','E2','W2','E3','W3','E4','W4','E5'];assert data['panel_order']==names and sum(map(len,full.values()))==1036
    links=[[2,39,2,74,32],[6,57,8,58,33],[6,68,7,71,34]];assert data['full_links']==links
    assert len(report['records'])==28 and report['conditions']==2324
    seen=set();summary=[];example=None
    for r in report['records']:
        body=r['body'];allow=r['allow_center'];mask=r['mask'];seen.add((body,allow,mask));shift=int(body)
        rows=[full[n][shift:-10] for n in names];local=[[a,s-shift,b,t-shift,l] for a,s,b,t,l in select(links,mask)]
        assert sum(map(len,rows))==(937 if body else 946) and len(r['centers'])==83
        for H,case in enumerate(r['centers']):
            assert case['H']==H
            p=B.build(rows,83,H,local,allow);assert len(p['components'])==case['components'] and len(p['equations'])==case['equations']
            validate(p,case['certificate'])
            if example is None and case['certificate']['status']=='PARITY_CONTRADICTION':example=(p,case['certificate'])
        counts={s:sum(c['certificate']['status']==s for c in r['centers']) for s in ['STRUCTURAL','PARITY_CONTRADICTION','PARITY_NOT_CONTRADICTED']}
        assert counts==r['status_counts'] and r['all_centers_obstructed']==(counts['PARITY_NOT_CONTRADICTED']==0)
        summary.append(dict(body=body,allow_center=allow,mask=mask,remaining_parity_centers=counts['PARITY_NOT_CONTRADICTED'],certified_obstructed=r['all_centers_obstructed']))
    assert seen==set(itertools.product([False,True],[False,True],range(1,8)))
    assert len(cal['cases'])==32 and cal['seed']==9001 and cal['status']=='PASS'
    physical_count=0;key_hashes=[]
    for case in cal['cases']:
        k=case['key']['depth'];deck=case['key']['deck'];H=deck[k];shift=int(case['body']);rows=[r[shift:] for r in case['full_rows']]
        assert rows==case['rows'] and len(rows)==3 and list(map(len,rows))==[10,10,10]
        local=[[a,s-shift,b,t-shift,l] for a,s,b,t,l in case['full_links']];assert local==case['links']==[[0,2,1,3,2],[1,5,2,4,2],[0,6,2,7,2]]
        keyhash=hashlib.sha256(json.dumps(case['key'],sort_keys=True,separators=(',',':')).encode()).hexdigest();assert keyhash==case['key_sha256'];key_hashes.append(keyhash)
        assert B.physical(deck,k,rows)==case['slots']
        empty=B.build(rows,5,H,[],case['allow_center']);assert len(empty['components'])==4 and empty['equations']==[] and not empty['structural']
        for mask in range(1,8):
            chosen=select(local,mask);prob=B.build(rows,5,H,chosen,case['allow_center']);assert not prob['structural'] and not parity(prob)[0]
            B.satisfy(prob,deck,k)
            for d in itertools.permutations(range(5)):
                depth=d.index(H);q=B.physical(d,depth,rows)
                if not case['allow_center'] and any(depth in row for row in q):continue
                if not all(q[a][s:s+l]==q[b][t:t+l] for a,s,b,t,l in chosen):continue
                B.satisfy(prob,d,depth);physical_count+=1
    problem,certificate=example
    for indices in [[],certificate['indices']+[certificate['indices'][0]],[len(problem['equations'])]]:
        bad=dict(certificate,indices=indices)
        try:validate(problem,bad)
        except (AssertionError,IndexError):pass
        else:raise AssertionError('bad parity certificate accepted')
    minima=[]
    for body,allow in itertools.product([False,True],repeat=2):
        excluded=[r['mask'] for r in report['records'] if r['body']==body and r['allow_center']==allow and r['all_centers_obstructed']]
        minimal=[m for m in excluded if not any(n!=m and n&m==n for n in excluded)]
        minima.append(dict(body=body,allow_center=allow,minimal_tested_masks=minimal))
    audit=dict(status='PASS',checker_sha256=sha(__file__),independent_compiler_sha256=sha(ROOT/'experiments/bank_relations/check.py'),
        report_sha256=sha(OUT/'report.json'),conditions=2324,positive_fixtures=32,exhaustive_compatible_key_subset_checks=physical_count,
        key_hashes=key_hashes,damaged_certificates_rejected=3,minimal_tested_subsets=minima,summary=summary,
        limitation='Conditional fixed-insertion/window proof only; PARITY_NOT_CONTRADICTED is not feasible key; same-agent independent implementation, not external replication.')
    with (OUT/'audit.json').open('x',encoding='utf-8') as f:json.dump(audit,f,indent=2)
    print(json.dumps({k:v for k,v in audit.items() if k not in ['summary','key_hashes']}))

if __name__=='__main__':main()
