import gzip
import hashlib
import itertools
import json
from pathlib import Path
import sys
import time
import regenerate
from pysat.solvers import Solver

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
WINDOWS=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]
ANCHORS=[56,25,11]


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def induced(chart,p,n):
    return {x:chart.index(sum(1<<p[c] for c in range(n) if mask>>c&1)) for x,mask in enumerate(chart)}


def transport(rows):
    paths={}
    for name,row in rows.items():
        board=[-1]+list(range(83));blank=0;path=[]
        for c in row:
            target=board.index(c);path.append((blank,target));board[blank],board[target]=board[target],board[blank];blank=target
        paths[name]=path
    maps=[]
    for a,s,e,b,t in WINDOWS:
        m={}
        for k in range(e-s):
            for x,y in zip(paths[a][s+k],paths[b][t+k]):
                assert x not in m or m[x]==y;m[x]=y
        assert len(set(m.values()))==len(m);maps.append(m)
    return maps


def semantic(case):
    n=case['n'];masks=[sum(1<<c for c in t) for t in itertools.combinations(range(n),3)]
    maps=[{int(k):v for k,v in m.items()} for m in case['maps']]
    charts=[case['fixed']] if case['fixed'] else ([7]+list(tail) for tail in itertools.permutations(masks[1:]) if tail[0]==case['anchor'])
    for chart in charts:
        if all(any(all(induced(chart,p,n)[x]==y for x,y in m.items()) for p in itertools.permutations(range(n))) for m in maps):return True
    return False


def supplied(source,receipt,maps):
    h=receipt['rename'];assert sorted(h)==list(range(9)) and set(h[:3])=={0,1,2}
    masks=[sum(1<<c for c in t) for t in itertools.combinations(range(9),3)]
    truth=[7]+[masks[source['initial_board'].index(c)] for c in range(83)]
    assert [sum(1<<h[c] for c in range(9) if mask>>c&1) for mask in truth]==receipt['chart']
    assert receipt['chart'][1]==receipt['anchor'] in ANCHORS
    for m,p in zip(maps,receipt['actions']):
        assert sorted(p)==list(range(9));full=induced(receipt['chart'],p,9);assert all(full[x]==y for x,y in m.items())
    for check in receipt['checks']:
        drop=check['drop'];remaining=[m for i,m in enumerate(maps) if i!=drop];actions=[p for i,p in enumerate(receipt['actions']) if i!=drop]
        top,clauses,counters=regenerate.build(9,remaining,receipt['anchor']);value=regenerate.assignment(top,counters,receipt['chart'],actions,9);signed=set(value)
        assert all(any(lit in signed for lit in c) for c in clauses)
        assert hashlib.sha256(regenerate.dimacs(top,clauses)).hexdigest()==check['cnf_sha256']
        assert hashlib.sha256(json.dumps(value).encode()).hexdigest()==check['assignment_sha256']


def sat_case(name,record,maps):
    prefix=f"{name}_drop{record['drop']}_a{record['anchor_index']}";path=HERE/f'{prefix}.model.json'
    assert sha(path)==record['model_sha256'];values=json.loads(path.read_text());signed=set(values)
    top,clauses,_=regenerate.build(9,maps,record['anchor']);raw=regenerate.dimacs(top,clauses)
    assert hashlib.sha256(raw).hexdigest()==record['cnf_sha256'] and gzip.open(HERE/f'{prefix}.cnf.gz','rb').read()==raw
    assert len(values)==top and {abs(v) for v in values}==set(range(1,top+1))
    assert all(any(lit in signed for lit in c) for c in clauses)
    masks=[sum(1<<c for c in t) for t in itertools.combinations(range(9),3)];chart=[]
    for x in range(84):
        choice=[t for t in range(84) if 1+x*84+t in signed];assert len(choice)==1;chart.append(masks[choice[0]])
    assert chart[0]==7 and chart[1]==record['anchor'] and len(set(chart))==84
    actions=[]
    for j,m in enumerate(maps):
        p=[]
        for a in range(9):
            choice=[b for b in range(9) if 1+84*84+84*9+j*81+a*9+b in signed];assert len(choice)==1;p.append(choice[0])
        assert sorted(p)==list(range(9));actions.append(p);full=induced(chart,p,9);assert all(full[x]==y for x,y in m.items())
    out={'chart':chart,'actions':actions,'drop':record['drop'],'anchor_index':record['anchor_index'],'cnf_sha256':record['cnf_sha256']}
    (HERE/f'{prefix}.witness.json').write_text(json.dumps(out,indent=2)+'\n');return out


def proof_case(name,r,maps):
    prefix=f"{name}_drop{r['drop']}_a{r['anchor_index']}";top,clauses,_=regenerate.build(9,maps,r['anchor']);raw=regenerate.dimacs(top,clauses)
    assert hashlib.sha256(raw).hexdigest()==r['cnf_sha256'] and gzip.open(HERE/f'{prefix}.cnf.gz','rb').read()==raw
    path=HERE/f'{prefix}.drup.gz';assert sha(path)==r['proof_sha256'];proof=gzip.open(path,'rt',encoding='ascii').read().splitlines();assert len(proof)==r['proof_lines']
    if len(proof)>500000:return {'status':'UNKNOWN_PROOF_BUDGET','proof_lines':len(proof)}
    sys.path.insert(0,str(ROOT/'experiments/triple_action_rup'));import checker
    begin=time.monotonic();out=checker.verify(top,clauses,proof);seconds=time.monotonic()-begin
    if seconds>300:out['status']='UNKNOWN_PROOF_BUDGET'
    out['seconds']=seconds;out['proof_sha256']=r['proof_sha256'];(HERE/f'{prefix}.checked.json').write_text(json.dumps(out,indent=2)+'\n');return out


def main():
    r=json.loads((HERE/'result.json').read_text());assert r['complete']
    for p,h in r['hashes'].items():assert sha(ROOT/p)==h
    calibration=json.loads((HERE/'calibration.json').read_text());triples=list(itertools.combinations(range(9),3))
    for k,group in enumerate(calibration['anchor_orbits']):assert set(group)=={sum(1<<c for c in t) for t in triples if len(set(t)&{0,1,2})==k}
    counts={'SAT':0,'UNSAT':0}
    assert len(calibration['tiny'])==320
    for case in calibration['tiny']:
        expected=semantic(case);assert expected==case['expected'];maps=[{int(k):v for k,v in m.items()} for m in case['maps']]
        _,clauses,_=regenerate.build(case['n'],maps,case['anchor'],case['fixed'])
        with Solver(name='m22',bootstrap_with=clauses) as solver:assert solver.solve()==expected
        if not expected:assert case['rup']['status']=='CHECKED_RUP_UNSAT'
        counts['SAT' if expected else 'UNSAT']+=1
    corpus=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,corpus.values()))==1036
    sources=json.loads((ROOT/'experiments/moving_triple_blank/sources.json').read_text());known=json.loads((HERE/'supplied.json').read_text())
    old=json.loads((ROOT/'experiments/triple_action_cnf/result.json').read_text())
    sourcepath='experiments/moving_triple_blank/sources.json';assert old['hashes'][sourcepath]==sha(ROOT/sourcepath)
    prior=json.loads((ROOT/'experiments/triple_action_rup/audit.json').read_text());assert prior['status']=='PASS' and prior['supplied_full_positive_cells']==2072
    for s,p in zip(sources,known,strict=True):supplied(s,p,transport(s['panels']))
    summaries=[];witnesses=[]
    for i,phase in enumerate(r['phases']):
        name=['actual','source_0','source_1'][i];assert name==phase['name'];rows=corpus if i==0 else sources[i-1]['panels'];maps=transport(rows)
        assert maps==[{int(k):v for k,v in m.items()} for m in phase['maps']]
        groups={}
        for drop in range(4):
            records=[t for t in phase['terminal'].values() if t['drop']==drop];remaining=[m for j,m in enumerate(maps) if j!=drop]
            sats=[t for t in records if t['status']=='SAT']
            if sats:
                for t in sats:witnesses.append({'name':name,**sat_case(name,t,remaining)})
                assert phase['groups'][str(drop)]=='SAT';groups[str(drop)]='SAT_GEOMETRY'
            elif len(records)==3 and all(t['status']=='UNSAT' for t in records):
                assert phase['groups'][str(drop)]=='ALL_ANCHORS_UNSAT'
                proofs=[proof_case(name,t,remaining) for t in records]
                groups[str(drop)]='CERTIFIED_UNSAT_GEOMETRY' if all(p['status']=='CHECKED_RUP_UNSAT' for p in proofs) else 'UNSAT_UNCERTIFIED'
            else:assert phase['groups'][str(drop)]=='UNKNOWN_BUDGET';groups[str(drop)]='UNKNOWN_NATIVE'
        summaries.append({'name':name,'groups':groups,'seconds':phase['seconds']})
    minimal=all(v=='SAT_GEOMETRY' for v in summaries[0]['groups'].values())
    out={'status':'PASS','tiny_semantic_oracles':counts,'anchor_class_sizes':[20,45,18],'supplied_full_sources':2,
         'phases':summaries,'actual_full_four_word_conflict_proven_inclusion_minimal':minimal,
         'sat_witnesses':len(witnesses),'result_sha256':sha(HERE/'result.json'),'auditor_sha256':sha(Path(__file__)),
         'independent_cnf_regenerator_sha256':sha(HERE/'regenerate.py'),'prior_certified_four_word_audit_sha256':sha(ROOT/'experiments/triple_action_rup/audit.json')}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))


if __name__=='__main__':main()
