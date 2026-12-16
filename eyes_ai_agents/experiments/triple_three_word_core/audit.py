from concurrent.futures import ThreadPoolExecutor,as_completed
import gzip
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import sys
import threading
import time
import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PREVIOUS=ROOT/'experiments/triple_action_cnf'
sys.path.insert(0,str(PREVIOUS))
spec=importlib.util.spec_from_file_location('independent_core_cnf',PREVIOUS/'proof_audit.py')
cnf=importlib.util.module_from_spec(spec);spec.loader.exec_module(cnf)
sys.path.insert(0,str(ROOT/'experiments/triple_action_rup'));import checker
WINDOWS=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E1',34,50,'W1',34)]


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def transport(rows):
    histories={}
    for name,row in rows.items():
        where=list(range(1,84));blank=0;path=[]
        for c in row:
            target=where[c];path.append((blank,target));where[c],blank=blank,target
        histories[name]=path
    maps=[]
    for a,s,e,b,t in WINDOWS:
        pairs=[(x,y) for k in range(e-s) for x,y in zip(histories[a][s+k],histories[b][t+k])];m=dict(pairs)
        assert all(m[x]==y for x,y in pairs) and len(set(m.values()))==len(m);maps.append(m)
    return maps


def data_check(record,maps):
    raw=gzip.open(HERE/f"actual_{record['index']:03}.cnf.gz",'rb').read();assert hashlib.sha256(raw).hexdigest()==record['cnf_sha256']
    top,clauses=cnf.parse(raw);expected_top,expected,_=cnf.regenerate(9,maps,record['last'])
    assert top==expected_top==record['variables'] and clauses==expected and len(clauses)==record['clauses']
    return top,clauses


def check_proof(task):
    maps,record=task;started=time.monotonic();flag=np.zeros(1,np.int8)
    timer=threading.Timer(300,lambda:flag.__setitem__(0,1));timer.daemon=True;timer.start()
    try:
        top,clauses=data_check(record,maps);prefix=f"actual_{record['index']:03}";path=HERE/f'{prefix}.drup.gz'
        assert sha(path)==record['proof_sha256'];original=gzip.open(path,'rt',encoding='ascii').read().splitlines();assert len(original)==record['proof_lines']
        additions=[line.strip() for line in original if line.strip() and line.split()[0]!='d']
        normalized='\n'.join(additions)+'\n' if additions else '';normalpath=HERE/f'{prefix}.additions.drup.gz'
        with gzip.open(normalpath,'wt',encoding='ascii',newline='\n') as f:f.write(normalized)
        verdict=checker.verify(top,clauses,additions,flag) if len(additions)<=500000 else {'status':'UNKNOWN_PROOF_BUDGET'}
        out={'index':record['index'],'verification':verdict,'seconds':time.monotonic()-started,
             'cnf_sha256':record['cnf_sha256'],'original_proof_sha256':record['proof_sha256'],
             'original_lines':len(original),'additions_lines':len(additions),
             'addition_text_sha256':hashlib.sha256(normalized.encode('ascii')).hexdigest(),'addition_gzip_sha256':sha(normalpath)}
        (HERE/f'{prefix}.checked.json').write_text(json.dumps(out,indent=2)+'\n');return out
    finally:timer.cancel()


def check_positive(p,maps):
    top,clauses,counters=cnf.regenerate(9,maps,p['actions'][-1]);masks=[sum(1<<c for c in t) for t in itertools.combinations(range(9),3)];true=set()
    for x,mask in enumerate(p['chart']):
        true.add(1+x*84+masks.index(mask))
        for c in range(9):
            if mask>>c&1:true.add(1+84*84+x*9+c)
    for j,action in enumerate(p['actions'][:-1]):
        for a,b in enumerate(action):true.add(1+84*84+84*9+j*81+a*9+b)
    for v,prefix in counters:
        if any(x in true for x in prefix):true.add(v)
    values=[i if i in true else -i for i in range(1,top+1)];signed=set(values)
    assert all(any(lit in signed for lit in c) for c in clauses)
    assert hashlib.sha256(json.dumps(values).encode()).hexdigest()==p['assignment_sha256']
    raw=('p cnf '+str(top)+' '+str(len(clauses))+'\n'+''.join(' '.join(map(str,c))+' 0\n' for c in clauses)).encode()
    assert hashlib.sha256(raw).hexdigest()==p['cnf_sha256']
    assert len(set(p['chart']))==84 and p['chart'][0]==7
    for mapping,action in zip(maps,p['actions']):
        assert sorted(action)==list(range(9))
        for x,y in mapping.items():assert sum(1<<action[c] for c in range(9) if p['chart'][x]>>c&1)==p['chart'][y]


def sat_case(record,maps):
    top,clauses=data_check(record,maps);path=HERE/f"actual_{record['index']:03}.model.json";assert sha(path)==record['model_sha256']
    values=json.loads(path.read_text());signed=set(values);assert len(values)==top and all(any(lit in signed for lit in c) for c in clauses)
    masks=[sum(1<<c for c in t) for t in itertools.combinations(range(9),3)];chart=[]
    for x in range(84):
        chosen=[t for t in range(84) if 1+x*84+t in signed];assert len(chosen)==1;chart.append(masks[chosen[0]])
    actions=[]
    for j in range(2):
        p=[]
        for a in range(9):
            chosen=[b for b in range(9) if 1+84*84+84*9+j*81+a*9+b in signed];assert len(chosen)==1;p.append(chosen[0])
        assert sorted(p)==list(range(9));actions.append(p)
    actions.append(record['last'])
    for mapping,p in zip(maps,actions):
        for x,y in mapping.items():assert sum(1<<p[c] for c in range(9) if chart[x]>>c&1)==chart[y]
    out={'chart':chart,'actions':actions,'word_indices':[0,1,3],'case':record['index']};(HERE/'actual.witness.json').write_text(json.dumps(out,indent=2)+'\n');return out


def main():
    result=json.loads((HERE/'result.json').read_text());assert result['complete'] and result['word_indices']==[0,1,3]
    for p,h in result['hashes'].items():assert sha(ROOT/p)==h
    assert sha(HERE/'encoding.py')==sha(PREVIOUS/'encoding.py') and sha(HERE/'engine.py')==sha(PREVIOUS/'run.py')
    oldtiny=json.loads((PREVIOUS/'tiny.json').read_text());newtiny=json.loads((HERE/'calibration.json').read_text());assert len(oldtiny)==len(newtiny)==320
    for old,new in zip(oldtiny,newtiny):
        for field in ('n','maps','last','expected'):assert old[field]==new[field]
        assert old.get('chart')==new.get('chart')
        if not new['expected']:assert new['rup']['status']=='CHECKED_RUP_UNSAT'
    prior=json.loads((ROOT/'experiments/triple_action_rup/audit.json').read_text());assert prior['status']=='PASS'
    corpus=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,corpus.values()))==1036;maps=transport(corpus)
    phase=result['phase'];assert phase['maps']==[{str(k):v for k,v in m.items()} for m in maps]
    old=json.loads((PREVIOUS/'result.json').read_text());assert phase['cases']==old['phases'][0]['cases'] and len(phase['cases'])==9
    sources=json.loads((ROOT/'experiments/moving_triple_blank/sources.json').read_text());positive=json.loads((HERE/'positive.json').read_text());assert len(positive)==3
    for i,p in enumerate(positive):check_positive(p,transport(sources[0 if i==0 else 1]['panels']))
    proofs=[];verdict='UNKNOWN_NATIVE'
    if phase['status']=='SAT':
        for r in phase['terminal'].values():
            if r['status']=='SAT':sat_case(r,maps)
        verdict='SAT_GEOMETRY'
    elif phase['status']=='ALL_CASES_UNSAT':
        assert len(phase['terminal'])==9;checker.verify(1,[[1],[-1]],[])
        with ThreadPoolExecutor(max_workers=4) as pool:
            jobs=[pool.submit(check_proof,(maps,phase['terminal'][str(i)])) for i in range(9)]
            for job in as_completed(jobs):
                p=job.result();proofs.append(p);print('core proof',p['index'],p['verification']['status'],round(p['seconds'],3),flush=True)
        verdict='CERTIFIED_THREE_WORD_GEOMETRY_EXCLUSION' if all(p['verification']['status']=='CHECKED_RUP_UNSAT' and p['seconds']<300 for p in proofs) else 'UNSAT_UNCERTIFIED'
    out={'status':'PASS','actual_verdict':verdict,'word_indices':[0,1,3],'proofs':sorted(proofs,key=lambda p:p['index']),
         'positive_clause_witnesses':3,'unchanged_encoder_tiny_cases':320,'result_sha256':sha(HERE/'result.json'),
         'auditor_sha256':sha(Path(__file__)),'independent_regenerator_sha256':sha(PREVIOUS/'proof_audit.py'),
         'rup_checker_sha256':sha(ROOT/'experiments/triple_action_rup/checker.py')}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(verdict,flush=True)


if __name__=='__main__':main()
