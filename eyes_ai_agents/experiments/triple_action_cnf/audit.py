"""Independent semantics, regenerated clauses, native witnesses and proof receipts."""
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import proof_audit as independent
from pysat.solvers import Solver

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
WINDOWS=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def counter_oracle():
    checked=0
    for n in range(1,9):
        clauses=[list(range(1,n+1))]
        if n>1:
            clauses.append([-1,n+1])
            for i in range(1,n-1): clauses.extend([[-i-1,n+i+1],[-n-i,n+i+1],[-i-1,-n-i]])
            clauses.append([-n,-(2*n-1)])
        for primary in range(1<<n):
            exists=False
            for auxiliary in range(1<<max(0,n-1)):
                value=primary|(auxiliary<<n); checked+=1
                satisfies=all(any(bool(value>>(abs(lit)-1)&1)==(lit>0) for lit in clause) for clause in clauses)
                exists|=satisfies
            assert exists==(primary.bit_count()==1)
    return checked


def induced(chart,p,n):
    out={}
    for x,mask in enumerate(chart):
        image=sum(1<<p[c] for c in range(n) if mask>>c&1); out[x]=chart.index(image)
    return out


def expected(case):
    n=case['n']; maps=[{int(k):v for k,v in m.items()} for m in case['maps']]
    domain=[sum(1<<c for c in t) for t in itertools.combinations(range(n),3)]
    charts=[case['chart']] if 'chart' in case else ([7]+list(tail) for tail in itertools.permutations(domain[1:]))
    for chart in charts:
        lastmap=induced(chart,case['last'],n)
        if any(lastmap[x]!=y for x,y in maps[-1].items()): continue
        for p in itertools.permutations(range(n)):
            m=induced(chart,p,n)
            if all(m[x]==y for x,y in maps[0].items()): return True
    return False


def transport(rows):
    histories={}
    for name,row in rows.items():
        where=list(range(1,84)); blank=0; path=[]
        for c in row:
            v=where[c]; path.append((blank,v)); where[c],blank=blank,v
        histories[name]=path
    maps=[]
    for a,s,e,b,t in WINDOWS:
        pairs=[(x,y) for k in range(e-s) for x,y in zip(histories[a][s+k],histories[b][t+k])]
        m=dict(pairs); assert all(m[x]==y for x,y in pairs) and len(set(m.values()))==len(m); maps.append(m)
    return maps


def positive(source,receipt,maps):
    triples=list(itertools.combinations(range(9),3)); masks=[sum(1<<c for c in t) for t in triples]
    allowed=[t for t in triples if t not in ((0,1,2),(3,4,5),(0,3,4),(0,1,3))]
    heads={}
    for name,row in source['panels'].items():
        board=source['initial_board'][:]; head=list(range(9)); path=[head[:]]
        for t,command in enumerate(source['inputs'][name]):
            p=allowed[command]; old=triples.index(tuple(sorted(head[:3])))
            head=[head[i] for i in range(9) if i in p]+[head[i] for i in range(9) if i not in p]
            target=triples.index(tuple(sorted(head[:3]))); assert board[target]==row[t] and board[old]==-1
            board[target],board[old]=board[old],board[target]; path.append(head[:])
        heads[name]=path
    true_actions=[]
    for a,s,e,b,t in WINDOWS:
        assert source['inputs'][a][s:e]==source['inputs'][b][t:t+e-s]
        true_actions.append([heads[b][t][heads[a][s].index(c)] for c in range(9)])
    h={int(k):v for k,v in receipt['rename'].items()}; assert sorted(h.values())==list(range(9)) and {h[c] for c in range(3)}=={0,1,2}
    truth=[7]+[masks[source['initial_board'].index(c)] for c in range(83)]
    transformed=[sum(1<<h[c] for c in range(9) if mask>>c&1) for mask in truth]
    assert transformed==receipt['chart']
    actions=[]
    for p in true_actions:
        q=[None]*9
        for c in range(9): q[h[c]]=h[p[c]]
        actions.append(q)
    assert actions==receipt['actions']
    for m,p in zip(maps,actions):
        full=induced(transformed,p,9); assert all(full[x]==y for x,y in m.items())
    top,clauses,counters=independent.regenerate(9,maps,actions[-1]); count=84
    chosen=set()
    for x,mask in enumerate(transformed):
        chosen.add(1+x*count+masks.index(mask))
        for c in range(9):
            if mask>>c&1: chosen.add(1+count*count+x*9+c)
    for j,p in enumerate(actions[:-1]):
        for a,b in enumerate(p): chosen.add(1+count*count+count*9+j*81+a*9+b)
    for v,prefix in counters:
        if any(x in chosen for x in prefix): chosen.add(v)
    assignment=[i if i in chosen else -i for i in range(1,top+1)]
    signed=set(assignment); assert all(any(lit in signed for lit in clause) for clause in clauses)
    content=('p cnf '+str(top)+' '+str(len(clauses))+'\n'+''.join(' '.join(map(str,c))+' 0\n' for c in clauses)).encode()
    assert hashlib.sha256(content).hexdigest()==receipt['cnf_sha256']
    assert hashlib.sha256(json.dumps(assignment).encode()).hexdigest()==receipt['assignment_sha256']
    return {'cells':sum(map(len,source['panels'].values())),'variables':top,'clauses':len(clauses)}


def sat_witness(phase,record):
    prefix=f"{phase['name']}_{record['index']:03}"; path=HERE/f'{prefix}.model.json'
    assert sha(path)==record['model_sha256']; values=json.loads(path.read_text()); signed=set(values)
    content=gzip.open(HERE/f'{prefix}.cnf.gz','rb').read(); assert hashlib.sha256(content).hexdigest()==record['cnf_sha256']
    top,clauses=independent.parse(content); maps=[{int(k):v for k,v in m.items()} for m in phase['maps']]
    expected_top,expected,_=independent.regenerate(9,maps,record['last']); assert top==expected_top and clauses==expected
    assert len(values)==top and {abs(v) for v in values}==set(range(1,top+1))
    assert all(any(lit in signed for lit in clause) for clause in clauses)
    masks=[sum(1<<c for c in t) for t in itertools.combinations(range(9),3)]; chart=[]
    for x in range(84):
        selected=[t for t in range(84) if 1+x*84+t in signed]; assert len(selected)==1; chart.append(masks[selected[0]])
    assert chart[0]==7 and len(set(chart))==84
    actions=[]
    for j in range(3):
        p=[]
        for a in range(9):
            selected=[b for b in range(9) if 1+84*84+84*9+j*81+a*9+b in signed]; assert len(selected)==1; p.append(selected[0])
        assert sorted(p)==list(range(9)); actions.append(p)
    actions.append(record['last'])
    for m,p in zip(maps,actions):
        full=induced(chart,p,9); assert all(full[x]==y for x,y in m.items())
    return {'name':phase['name'],'case':record['index'],'verified_geometry':True}


def main():
    result=json.loads((HERE/'result.json').read_text()); assert result['complete']
    for path,digest in result['hashes'].items(): assert sha(ROOT/path)==digest
    counter_checks=counter_oracle()
    import rup
    assert rup.verify(1,[[1],[-1]],[])['status']=='CHECKED_RUP_UNSAT'
    try: rup.verify(2,[[1,2]],['0'])
    except AssertionError: pass
    else: raise AssertionError('checker accepted empty clause for satisfiable formula')
    small=json.loads((HERE/'tiny.json').read_text()); assert len(small)==320
    counts={'SAT':0,'UNSAT':0}
    for case in small:
        correct=expected(case); assert correct==case['expected']
        maps=[{int(k):v for k,v in m.items()} for m in case['maps']]
        top,clauses,_=independent.regenerate(case['n'],maps,case['last'],case.get('chart'))
        with Solver(name='m22',bootstrap_with=clauses) as s: assert s.solve()==correct
        if not correct: assert case['rup']['status']=='CHECKED_RUP_UNSAT'
        counts['SAT' if correct else 'UNSAT']+=1
    corpus=json.loads((ROOT/'data/corpus.json').read_text())['full']; assert sum(map(len,corpus.values()))==1036
    sources=json.loads((ROOT/'experiments/moving_triple_blank/sources.json').read_text()); supplied=json.loads((HERE/'supplied.json').read_text())
    positives=[positive(s,r,transport(s['panels'])) for s,r in zip(sources,supplied,strict=True)]
    old=json.loads((ROOT/'experiments/moving_triple_cycle_types/result.json').read_text())
    allcases=json.loads((ROOT/'experiments/canonical_triple_action/canonical_tables.json').read_text())['9']
    native_witnesses=[]
    for i,phase in enumerate(result['phases']):
        rows=corpus if i==0 else sources[i-1]['panels']; assert phase['name']==['actual','source_0','source_1'][i]
        assert transport(rows)==[{int(k):v for k,v in m.items()} for m in phase['maps']]
        def type_of(p):
            todo=set(range(9)); sizes=[]
            while todo:
                start=min(todo); x=start; seen=[]
                while x not in seen: seen.append(x); x=p[x]
                todo.difference_update(seen); sizes.append(len(seen))
            return sorted(sizes)
        allowed=old['phases'][i]['result']['records'][-1]['allowed']
        assert phase['cases']==[p for p in allcases if type_of(p) in allowed]
        for r in phase['trace']:
            assert r['last']==phase['cases'][r['index']] and r['limit'] in (2,8,32,128)
            if r['status']=='SAT': native_witnesses.append(sat_witness(phase,r))
    proofs=json.loads((HERE/'proof_audit.json').read_text())
    assert proofs['checker_sha256']==sha(HERE/'proof_audit.py') and proofs['rup_sha256']==sha(HERE/'rup.py')
    assert len(proofs['cases'])==9 and [p['index'] for p in proofs['cases']]==list(range(9))
    for proof in proofs['cases']:
        native=result['phases'][0]['terminal'][str(proof['index'])]
        assert native['status']=='UNSAT' and proof['cnf_sha256']==native['cnf_sha256'] and proof['proof_sha256']==native['proof_sha256']
        assert sha(HERE/f"actual_{proof['index']:03}.drup.gz")==native['proof_sha256']
    certified=proofs['status']=='ALL_NINE_CHECKED' and all(p['verification']['status']=='CHECKED_RUP_UNSAT' for p in proofs['cases'])
    out={'status':'PASS','counter_truth_assignments':counter_checks,'tiny_independent_oracles':counts,'supplied_full_sources':positives,'unknown_control_geometry_witnesses':native_witnesses,
         'actual_verdict':'CERTIFIED_CONDITIONAL_TRIPLE_GEOMETRY_EXCLUSION' if certified else 'UNSAT_NOT_INDEPENDENTLY_CERTIFIED',
         'actual_proofs_checked':sum(p['verification']['status']=='CHECKED_RUP_UNSAT' for p in proofs['cases']),
         'result_sha256':sha(HERE/'result.json'),'proof_audit_sha256':sha(HERE/'proof_audit.json'),'auditor_sha256':sha(Path(__file__)),
         'cnf_regenerator_sha256':sha(HERE/'proof_audit.py'),'rup_sha256':sha(HERE/'rup.py')}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))


if __name__=='__main__': main()
