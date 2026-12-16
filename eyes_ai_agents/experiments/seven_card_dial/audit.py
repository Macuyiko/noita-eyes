"""Reuse hash-bound independent N754 formula semantics, relax only9clauses."""
import importlib.util
import itertools
import json
import math
import random
from collections import Counter
from pathlib import Path
from hashlib import sha256
import prototype

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
HELPER=ROOT/'experiments/seven_card_cycles/audit.py'
spec=importlib.util.spec_from_file_location('frozen_independent_formula',HELPER)
A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A)
def sha(p):return sha256(p.read_bytes()).hexdigest()
def action(p,t,b):
    out=tuple(p[x] for x in t)
    return A.cyc(tuple(reversed(out)) if b else out)
def sat(c,v):return any(v[abs(z)]==(z>0) for z in c)

def formula(n,labels,maps,last):
    m=A.formula(n,labels,maps,last);removed=[];per=n*(n-1)//2-1
    for j,t in enumerate(m['twists']):
        s=m['chains'][(j+1)*per-1][0]
        for c in ([-t,m['mode']],[-t,s],[-m['mode'],-s,t]):
            assert m['clauses'].count(c)==1;m['clauses'].remove(c);removed.append(c)
    assert len(removed)==9 and all(abs(v)!=m['mode'] for c in m['clauses'] for v in c)
    return m,removed

def main():
    result=json.loads((HERE/'result.json').read_bytes());assert not result['actual_unrun']
    for name,h in result['hashes'].items():assert sha(ROOT/name)==h
    prior=json.loads((ROOT/'experiments/seven_card_cycles/audit.json').read_bytes())
    assert prior['status']=='PASS' and prior['auditor_sha256']==sha(HELPER)
    assert sha(HERE/'geometry.py')==sha(ROOT/'experiments/seven_card_cycles/encoding.py')
    assert sha(HERE/'proof.py')==sha(ROOT/'experiments/seven_card_cycles/proof.py')
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,full.values()))==1036
    windows=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]
    maps=[];groups=[{i} for i in range(83)]
    for a,s,e,b,t in windows:
        edges=list(zip(full[a][s:e],full[b][t:t+e-s],strict=True));d=dict(edges)
        assert all(d[x]==y for x,y in edges) and len(set(d.values()))==len(d);maps.append(d)
        for x,y in d.items():
            u=next(g for g in groups if x in g);v=next(g for g in groups if y in g)
            if u is not v:u.update(v);groups.remove(v)
    labels=sorted(max(groups,key=len));assert labels==result['labels'] and len(labels)==68
    actual=[{a:b for a,b in d.items() if a in labels} for d in maps]
    assert actual==[{int(a):b for a,b in d.items()} for d in result['maps']]
    last=[1,2,0,3,4,5,6];ss=A.space(7);allowed=set();checks=0
    for p in itertools.permutations(range(7)):
        remaining=set(range(7));lengths=[]
        while remaining:
            x=min(remaining);cycle=[]
            while x not in cycle:cycle.append(x);remaining.remove(x);x=p[x]
            lengths.append(len(cycle))
        f=lengths.count(1);two=lengths.count(2);three=lengths.count(3)
        for bit in (0,1):
            expected=2*two*f if bit else 2*(math.comb(f,3)+three)
            assert sum(action(p,t,bit)==t for t in ss)==expected
            if any(p[p[x]]!=x for x in range(7)) and expected>=8:allowed.add((tuple(sorted(lengths)),bit))
            for t in ss:
                a,b,c=sorted(t);restricted=int(p[a]>p[b])+int(p[a]>p[c])+int(p[b]>p[c])
                assert A.sign(action(p,t,bit))==A.sign(t)^(restricted%2)^bit;checks+=1
    assert allowed=={((1,1,1,1,3),0)}
    sources=json.loads((HERE/'sources.json').read_bytes());checked=0
    data=[]
    for i,s in enumerate(sources):
        chart={int(c):tuple(t) for c,t in s['chart'].items()};ms=[{int(a):b for a,b in d.items()} for d in s['maps']]
        assert any(s['flips'][:3]) and s['flips'][:3]!=[A.sign(p) for p in s['actions'][:3]]
        data.append((f'source{i}',chart,ms,s['actions'],s['flips']))
    data.append(('actual',None,actual,None,None))
    for name,q,ms,ps,bs in data:
        m,removed=formula(7,labels,ms,last)
        raw=(HERE/(name+'.cnf')).read_text().splitlines();clauses=[tuple(sorted(map(int,line.split()[:-1]))) for line in raw[1:]]
        assert int(raw[0].split()[2])==m['top'] and Counter(clauses)==Counter(tuple(sorted(c)) for c in m['clauses']);checked+=len(clauses)
        receipt=json.loads((HERE/(name+'.json')).read_bytes());assert receipt['cnf_sha256']==sha(HERE/(name+'.cnf'))
        if q is not None:
            v=A.truth(m,q,ps,0)
            for z,bit in zip(m['twists'],bs[:3],strict=True):v[z]=bool(bit)
            assert all(sat(c,v) for c in m['clauses'])
            native=json.loads((HERE/(name+'.model.json')).read_bytes())
            assert receipt['model_sha256']==sha(HERE/(name+'.model.json'))
            assert all(sat(c,native['values']) for c in m['clauses'])
            for chart,actions,flips in ((q,ps,bs),({int(c):tuple(t) for c,t in native['chart'].items()},native['actions'],native['flips'])):
                assert len(set(chart.values()))==68
                for d,p,b in zip(ms,actions,flips,strict=True):assert all(action(p,chart[x],b)==chart[y] for x,y in d.items())
        else:
            old=(ROOT/'experiments/seven_card_cycles/actual.cnf').read_text().splitlines()
            oldclauses=Counter(tuple(sorted(map(int,line.split()[:-1]))) for line in old[1:])
            assert Counter(clauses)+Counter(tuple(sorted(c)) for c in removed)==oldclauses
    rng=random.Random(755999);commands=0;covariance=0
    for _ in range(32):
        key=rng.sample(range(83),83);h=rng.sample(range(7),7);b=rng.randrange(2)
        word=[rng.randrange(33) for _ in range(256)];out=prototype.encrypt(word,key,h,b)
        assert prototype.decrypt(out,key,h,b)==word;commands+=len(word)
        p=rng.sample(range(7),7);flip=rng.randrange(2);right=[p[x] for x in h]
        other=prototype.encrypt(word,key,right,b^flip)
        inverse={c:i for i,c in enumerate(key)};index={t:i for i,t in enumerate(ss)}
        for x,y in zip(out,other,strict=True):
            slot=inverse[x]
            if slot>=70:assert x==y
            else:assert key[index[action(p,ss[slot],flip)]]==y
            covariance+=1
    check=json.loads((HERE/'proof_check.json').read_bytes());producer=json.loads((HERE/'proof_producer.json').read_bytes())
    assert check['verified'] and check['exit_code']==0 and producer['status']=='UNSAT'
    assert check['cnf_sha256']==producer['cnf_sha256']==sha(HERE/'actual.cnf')
    assert check['proof_sha256']==producer['proof_sha256']==sha(HERE/'actual.drat')
    assert check['log_sha256']==sha(HERE/'proof_check.log')
    checker=ROOT/'experiments/ordered_unsat_proof/drat-trim.exe'
    assert check['checker_sha256']==sha(checker) and check['checker_source_sha256']==sha(checker.with_suffix('.c'))
    assert 's VERIFIED' in (HERE/'proof_check.log').read_text()
    out=dict(status='PASS',semantically_regenerated_clauses=checked,independent_action_parity_checks=checks,
             exact_prior_relaxation_removed_clauses=9,admissible_stutter=[dict(type=list(t),flip=b) for t,b in sorted(allowed)],
             prototype_roundtrip_commands=commands,prototype_covariance_cells=covariance,
             certified_conditional_geometry_exclusion=True,actual_key_or_plaintext=False,
             result_sha256=sha(HERE/'result.json'),auditor_sha256=sha(Path(__file__)),
             formula_helper_sha256=sha(HELPER),prototype_sha256=sha(HERE/'prototype.py'),
             proof_receipt_sha256=sha(HERE/'proof_check.json'))
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))

if __name__=='__main__':main()
